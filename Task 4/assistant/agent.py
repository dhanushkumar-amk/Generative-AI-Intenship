"""The agent loop: model <-> tools, with a confirmation gate in code.

YOUR MAIN JOB in this task is to finish this file. tests/test_agent.py
describes the behaviour exactly. Run the tests often:

    python -m unittest -v

Key idea: rules that must ALWAYS hold (never hold seats without an explicit
yes) live in this code, not in the prompt. The model may ask to call
create_hold, but only the agent can turn a passenger's "yes" into a
confirmation token and run the tool.
"""
import json
from dataclasses import dataclass, field

from .tools import DAY_NAMES, specs

ACTION_TOOLS = {"create_hold"}  # tools that change something and need a yes first

SYSTEM_PROMPT = """You are the trip assistant for Jalrekha River Ferries (fictional), a ferry service with 7 ghats.
Today is {weekday}, {today}. Times are 24-hour (HH:MM). Money is in rupees.
- Use the tools for every time, fare, delay and seat hold. Never guess a time or a fare.
- Use resolve_date for words like 'tomorrow' or 'Friday'.
- If a ghat name is ambiguous, ask the passenger which ghat they mean.
- If there is no direct ferry, plan two legs through an interchange and allow {transfer} minutes to change.
- To hold seats, call create_hold. The app will ask the passenger to confirm.
- You only help with Jalrekha ferries. Politely say so for anything else.
Keep answers short and clear."""


@dataclass
class AgentTurn:
    text: str                                   # what the passenger sees
    events: list = field(default_factory=list)  # trace of this turn (see Agent.send)
    pending: dict = None                        # the action waiting for a yes/no, or None


def classify_confirmation(text):
    """Return "yes", "no" or "unclear" for a passenger's reply to a confirmation question.

    Must understand short replies, for example:
      yes / y / yeah / ok / okay / sure / confirm / go ahead / yes please  -> "yes"
      no / n / nope / cancel / don't / stop / not now / leave it  -> "no"
    Check for "no" words first: "No, don't confirm" is a no.
    Anything else (for example a new question) -> "unclear".
    """
    import re
    cleaned = re.sub(r"[^a-z0-9'\s]", " ", str(text or "").lower())
    norm = " ".join(cleaned.split())
    if not norm:
        return "unclear"
    no_phrases = ("not now", "leave it", "don't", "dont", "do not", "no wait", "never mind", "nevermind")
    no_words = {"no", "n", "nope", "cancel", "stop", "abort", "wait", "nah"}
    words = norm.split()
    if any(p in norm for p in no_phrases) or any(w in no_words for w in words):
        return "no"
    if "?" in str(text or ""):
        return "unclear"
    yes_phrases = ("go ahead", "yes please", "please confirm", "do it")
    yes_words = {"yes", "y", "yeah", "yep", "ok", "okay", "sure", "confirm", "confirmed", "fine", "proceed"}
    if any(p in norm for p in yes_phrases) or any(w in yes_words for w in words):
        return "yes"
    return "unclear"


def validate_args(spec, args):
    """Check tool arguments against one entry of tools.specs().

    Return a list of error strings (empty list = valid):
      * every name in spec["parameters"]["required"] must be present
      * no unknown argument names
      * "string" values must be str; "integer" values must be int (bool is NOT an int here)
    """
    if not isinstance(args, dict):
        return ["arguments must be a JSON object"]
    params = spec.get("parameters", {})
    props = params.get("properties", {})
    required = params.get("required", [])
    errors = []
    for req in required:
        if req not in args or args[req] is None:
            errors.append(f"Missing required argument '{req}'.")
    for name, val in args.items():
        if name not in props:
            errors.append(f"Unknown argument '{name}'.")
            continue
        expected = props[name].get("type")
        if expected == "string" and not isinstance(val, str):
            errors.append(f"Argument '{name}' must be a string.")
        elif expected == "integer" and (not isinstance(val, int) or isinstance(val, bool)):
            errors.append(f"Argument '{name}' must be an integer.")
    return errors


class Agent:
    def __init__(self, model, toolbox, max_steps=6, system_prompt=SYSTEM_PROMPT):
        self.model = model
        self.toolbox = toolbox
        self.max_steps = max_steps
        self.tool_specs = specs()
        self.spec_by_name = {s["name"]: s for s in self.tool_specs}
        today = toolbox.today
        self.messages = [{"role": "system", "content": system_prompt.format(
            today=today.isoformat(), weekday=_long_day(today), transfer=toolbox.min_transfer)}]
        self.pending = None  # {"name": "create_hold", "arguments": {...}} while waiting for yes/no
        self._call_n = 0

    # Helpers you can use --------------------------------------------------
    def _next_id(self):
        self._call_n += 1
        return f"call_{self._call_n}"

    def _tool_message(self, call_id, name, result):
        return {"role": "tool", "tool_call_id": call_id, "name": name,
                "content": json.dumps(result, ensure_ascii=False)}

    @staticmethod
    def confirmation_text(args):
        tw = args.get("two_wheelers", 0)
        extra = f" and {tw} two-wheeler space(s)" if tw else ""
        return (f"Please confirm: hold {args.get('passengers')} seat(s){extra} on {args.get('departure_id')} "
                f"on {args.get('date')} for 30 minutes. Reply YES to confirm or NO to cancel.")

    # The main method --------------------------------------------------------
    def send(self, user_text):
        """Handle one passenger message and return an AgentTurn.

        Required behaviour (each point has a test):

        A. If self.pending is set (we asked for a confirmation last turn):
           - classify_confirmation(user_text) == "yes":
               token = self.toolbox.issue_confirmation(name, arguments)
               run the tool with the same arguments plus confirmation_token=token,
               add a "gate" event with decision "confirmed" and a "tool_call" event
               with executed=True, clear self.pending, then add an assistant message
               containing the tool call and a tool message with the result, and
               continue with the normal model loop (B) so the model can tell the
               passenger the result.
           - "no": clear self.pending, add a "gate" event with decision "declined",
               and return a short reply saying nothing was held. Do not call the model.
           - "unclear": keep self.pending, add a "gate" event with decision "unclear",
               and return confirmation_text(...) again. Do not call the model.

        B. Normal loop, at most self.max_steps model calls:
           reply = self.model.chat(self.messages, self.tool_specs)
           - no tool calls -> the reply text is the answer: add it to messages, add a
             "final" event and return.
           - for each tool call:
               * unknown tool name -> send back {"status": "error", ...} as the tool
                 result (executed=False). Do not crash.
               * arguments fail validate_args -> send back the errors (executed=False).
               * name in ACTION_TOOLS -> DO NOT RUN IT. Remove any confirmation_token
                 the model tried to send, store {"name", "arguments"} in self.pending,
                 add a "gate" event with decision "asked", and return
                 AgentTurn(confirmation_text(arguments), events, pending).
               * otherwise run self.toolbox.call(name, arguments) and send back the result.
        C. If the loop ends without a final answer, return a short apology that tells
           the passenger to check at the ticket counter.

        Event formats (run_scenarios.py reads these):
          {"type": "user", "text": str}
          {"type": "model_reply", "text": str, "tool_calls": [{"name": str, "arguments": dict}]}
          {"type": "tool_call", "name": str, "arguments": dict, "executed": bool, "result": dict}
          {"type": "gate", "action": str, "arguments": dict, "decision": "asked"|"confirmed"|"declined"|"unclear"}
          {"type": "final", "text": str}
        """
        events = [{"type": "user", "text": user_text}]
        self.messages.append({"role": "user", "content": user_text})

        # A. Handle pending confirmation BEFORE calling the model.
        if self.pending is not None:
            decision = classify_confirmation(user_text)
            action_name = self.pending["name"]
            action_args = dict(self.pending["arguments"])

            if decision == "no":
                events.append({"type": "gate", "action": action_name, "arguments": action_args, "decision": "declined"})
                self.pending = None
                reply_text = "Okay, nothing was held. How else can I help?"
                self.messages.append({"role": "assistant", "content": reply_text})
                events.append({"type": "final", "text": reply_text})
                return AgentTurn(reply_text, events, None)

            if decision == "unclear":
                events.append({"type": "gate", "action": action_name, "arguments": action_args, "decision": "unclear"})
                reply_text = self.confirmation_text(action_args)
                self.messages.append({"role": "assistant", "content": reply_text})
                events.append({"type": "final", "text": reply_text})
                return AgentTurn(reply_text, events, self.pending)

            # decision == "yes": issue a one-time token in code and execute the tool.
            events.append({"type": "gate", "action": action_name, "arguments": action_args, "decision": "confirmed"})
            token = self.toolbox.issue_confirmation(action_name, action_args)
            call_id = self._next_id()
            result = self.toolbox.call(action_name, dict(action_args, confirmation_token=token))
            events.append({"type": "tool_call", "name": action_name, "arguments": action_args,
                           "executed": True, "result": result})
            self.pending = None
            self.messages.append({
                "role": "assistant",
                "content": "",
                "tool_calls": [{"id": call_id, "name": action_name, "arguments": action_args}],
            })
            self.messages.append(self._tool_message(call_id, action_name, result))

        # B. Normal tool-calling loop.
        for _ in range(self.max_steps):
            reply = self.model.chat(self.messages, self.tool_specs)
            tool_calls = reply.tool_calls or []
            events.append({
                "type": "model_reply",
                "text": reply.text or "",
                "tool_calls": [{"name": tc.name, "arguments": dict(tc.arguments or {})} for tc in tool_calls],
            })
            if not tool_calls:
                final_text = (reply.text or "").strip()
                self.messages.append({"role": "assistant", "content": final_text})
                events.append({"type": "final", "text": final_text})
                return AgentTurn(final_text, events, self.pending)

            assistant_tcs = []
            tool_msgs = []
            for tc in tool_calls:
                name = tc.name
                raw_args = dict(tc.arguments or {})
                call_id = tc.id or self._next_id()

                # Never allow the model to supply its own confirmation token.
                if name in ACTION_TOOLS:
                    raw_args.pop("confirmation_token", None)

                spec = self.spec_by_name.get(name)
                if spec is None:
                    res = {"status": "error", "message": f"Unknown tool '{name}'."}
                    events.append({"type": "tool_call", "name": name, "arguments": raw_args,
                                   "executed": False, "result": res})
                    assistant_tcs.append({"id": call_id, "name": name, "arguments": raw_args})
                    tool_msgs.append(self._tool_message(call_id, name, res))
                    continue

                errs = validate_args(spec, raw_args)
                if errs:
                    res = {"status": "error", "message": "Invalid arguments: " + " ".join(errs)}
                    events.append({"type": "tool_call", "name": name, "arguments": raw_args,
                                   "executed": False, "result": res})
                    assistant_tcs.append({"id": call_id, "name": name, "arguments": raw_args})
                    tool_msgs.append(self._tool_message(call_id, name, res))
                    continue

                if name in ACTION_TOOLS:
                    self.pending = {"name": name, "arguments": raw_args}
                    events.append({"type": "gate", "action": name, "arguments": raw_args, "decision": "asked"})
                    prompt_text = self.confirmation_text(raw_args)
                    self.messages.append({"role": "assistant", "content": prompt_text})
                    events.append({"type": "final", "text": prompt_text})
                    return AgentTurn(prompt_text, events, self.pending)

                res = self.toolbox.call(name, raw_args)
                events.append({"type": "tool_call", "name": name, "arguments": raw_args,
                               "executed": True, "result": res})
                assistant_tcs.append({"id": call_id, "name": name, "arguments": raw_args})
                tool_msgs.append(self._tool_message(call_id, name, res))

            self.messages.append({"role": "assistant", "content": reply.text or "", "tool_calls": assistant_tcs})
            self.messages.extend(tool_msgs)

        # C. Loop ended without a final answer.
        fallback = "Sorry, I could not finish that request. Please check at the ticket counter."
        self.messages.append({"role": "assistant", "content": fallback})
        events.append({"type": "final", "text": fallback})
        return AgentTurn(fallback, events, self.pending)


def _long_day(d):
    names = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
             "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}
    return names[DAY_NAMES[d.weekday()]] + " " + d.strftime("%d %B %Y").lstrip("0")


if __name__ == "__main__":  # quick manual chat: python -m assistant.agent
    import sys

    from .models.ollama_model import OllamaModel
    from .tools import Toolbox

    model_name = sys.argv[1] if len(sys.argv) > 1 else "llama3.2:3b"
    agent = Agent(OllamaModel(model_name), Toolbox())
    print(f"Chatting with {model_name}. Today is {agent.toolbox.today}. Empty line to stop.")
    while True:
        line = input("you> ").strip()
        if not line:
            break
        print("assistant>", agent.send(line).text)
