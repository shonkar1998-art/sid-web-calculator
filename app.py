import streamlit as st
import ast
import operator as op

# --- Safe evaluator for basic math ---
OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.FloorDiv: op.floordiv,
    ast.UAdd: op.pos,
    ast.USub: op.neg,
}

def _eval(node):
    if isinstance(node, ast.BinOp):
        left = _eval(node.left)
        right = _eval(node.right)
        optype = type(node.op)
        if optype in OPS:
            return OPS[optype](left, right)
        raise ValueError("Unsupported operator")
    elif isinstance(node, ast.UnaryOp):
        operand = _eval(node.operand)
        optype = type(node.op)
        if optype in OPS:
            return OPS[optype](operand)
        raise ValueError("Unsupported unary operator")
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numbers are allowed")
    elif isinstance(node, ast.Expr):
        return _eval(node.value)
    else:
        raise ValueError("Unsupported expression")

def safe_eval(expr: str):
    # remove spaces
    expr = expr.replace(" ", "")
    if len(expr) > 200:
        raise ValueError("Expression too long")
    try:
        parsed = ast.parse(expr, mode="eval")
        return _eval(parsed.body)
    except ZeroDivisionError:
        raise
    except Exception:
        raise ValueError("Invalid expression")

# --- Streamlit UI ---
st.set_page_config(page_title="Web Calculator", page_icon="🧮", layout="centered")
st.title("🧮 Web Calculator")
st.caption("Built with Python + Streamlit")

# simple styling
st.markdown(
    '''
    <style>
    .display-box input {
        font-size: 28px !important;
        text-align: right !important;
        height: 56px !important;
    }
    .stButton>button {
        height: 56px;
        font-size: 20px;
        border-radius: 12px;
    }
    </style>
    ''',
    unsafe_allow_html=True
)

if "expr" not in st.session_state:
    st.session_state.expr = ""

def press(label: str):
    if label == "C":
        st.session_state.expr = ""
    elif label == "⌫":
        st.session_state.expr = st.session_state.expr[:-1]
    elif label == "=":
        if not st.session_state.expr:
            return
        try:
            result = safe_eval(st.session_state.expr)
            st.session_state.expr = str(result)
        except ZeroDivisionError:
            st.error("Division by zero is not allowed.")
        except Exception as e:
            st.error(str(e))
    else:
        st.session_state.expr += label

# Display
c = st.container()
with c:
    st.text_input(
        label="display",
        value=st.session_state.expr,
        key="display",
        disabled=True,
        label_visibility="collapsed",
        placeholder="0",
        help="Press buttons below to build an expression",
    )

rows = [
    ["C", "(", ")", "/"],
    ["7", "8", "9", "*"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["0", ".", "⌫", "="],
]

for row in rows:
    cols = st.columns(4, gap="small")
    for i, label in enumerate(row):
        if cols[i].button(label, use_container_width=True):
            press(label)
            st.rerun()
