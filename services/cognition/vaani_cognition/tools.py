"""Safe allowlisted tool router: blocks provisional speech, requires confirmation, deduplicates."""
from __future__ import annotations

import ast
import operator
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from vaani_contracts.errors import ToolAuthorizationError

_SAFE_OPS: dict[type[ast.AST], Callable[..., float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}


def safe_arithmetic_eval(expression: str) -> float:
    """Safely evaluate basic arithmetic (+, -, *, /, %) without exec/eval."""
    tree = ast.parse(expression.strip(), mode="eval")

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            val = _eval(node.operand)
            return val if isinstance(node.op, ast.UAdd) else -val
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
            return _SAFE_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        raise ValueError(f"Unsupported arithmetic expression element: {type(node).__name__}")

    return _eval(tree)


@dataclass(frozen=True, slots=True)
class ToolDefinition:
    name: str
    handler: Callable[[dict[str, Any]], dict[str, Any]]
    requires_confirmation: bool = False
    description: str = ""


@dataclass(frozen=True, slots=True)
class ToolCallRequest:
    tool_name: str
    arguments: dict[str, Any]
    idempotency_key: str
    from_committed_transcript: bool
    from_committed_llm: bool
    user_confirmed: bool = False
    confidence: float = 1.0


@dataclass(frozen=True, slots=True)
class ToolCallResult:
    tool_name: str
    idempotency_key: str
    ok: bool
    output: dict[str, Any]
    deduplicated: bool = False


class SafeToolRouter:
    """Allowlisted, idempotent, confirmation-gated tool executor."""

    def __init__(self, *, min_confidence: float = 0.7) -> None:
        self.min_confidence = min_confidence
        self._tools: dict[str, ToolDefinition] = {}
        self._seen_keys: dict[str, ToolCallResult] = {}
        self.audit_log: list[dict[str, Any]] = []
        self._register_defaults()

    def _register_defaults(self) -> None:
        self.register(
            ToolDefinition(
                name="get_local_time",
                handler=lambda _args: {"utc_iso": datetime.now(timezone.utc).isoformat()},
                requires_confirmation=False,
                description="Return current UTC timestamp.",
            )
        )
        self.register(
            ToolDefinition(
                name="calculate_expression",
                handler=lambda args: {"result": safe_arithmetic_eval(str(args["expression"]))},
                requires_confirmation=False,
                description="Safely evaluate basic arithmetic.",
            )
        )
        self.register(
            ToolDefinition(
                name="request_demo_action",
                handler=lambda args: {"status": "simulated_only", "action": str(args.get("action", ""))},
                requires_confirmation=True,
                description="High-impact action simulator requiring explicit user confirmation.",
            )
        )

    def register(self, tool: ToolDefinition) -> None:
        self._tools[tool.name] = tool

    def execute(self, request: ToolCallRequest) -> ToolCallResult:
        if not request.from_committed_transcript or not request.from_committed_llm:
            self.audit_log.append({"tool": request.tool_name, "decision": "denied_provisional"})
            raise ToolAuthorizationError(
                "Tool calls never execute from partial ASR or provisional LLM tokens."
            )
        if request.confidence < self.min_confidence:
            self.audit_log.append({"tool": request.tool_name, "decision": "denied_low_confidence"})
            raise ToolAuthorizationError(
                f"Tool confidence {request.confidence:.2f} below required {self.min_confidence:.2f}."
            )
        if not request.idempotency_key:
            raise ToolAuthorizationError("idempotency_key is required for tool execution.")
        if request.idempotency_key in self._seen_keys:
            cached = self._seen_keys[request.idempotency_key]
            return ToolCallResult(
                tool_name=cached.tool_name,
                idempotency_key=cached.idempotency_key,
                ok=cached.ok,
                output=cached.output,
                deduplicated=True,
            )
        tool = self._tools.get(request.tool_name)
        if tool is None:
            self.audit_log.append({"tool": request.tool_name, "decision": "denied_not_allowlisted"})
            raise ToolAuthorizationError(f"Tool is not allowlisted: {request.tool_name}")
        if tool.requires_confirmation and not request.user_confirmed:
            self.audit_log.append({"tool": request.tool_name, "decision": "awaiting_confirmation"})
            raise ToolAuthorizationError(
                f"High-impact tool '{request.tool_name}' requires explicit user confirmation."
            )
        output = tool.handler(request.arguments)
        result = ToolCallResult(request.tool_name, request.idempotency_key, True, output, False)
        self._seen_keys[request.idempotency_key] = result
        self.audit_log.append(
            {"tool": request.tool_name, "key": request.idempotency_key, "decision": "executed"}
        )
        return result
