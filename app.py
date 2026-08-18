import os
import platform
import subprocess
import sys
from pathlib import Path

import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Process Creation | Linux vs Windows",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CONSTANTS
# ============================================================

APP_DIR = Path(__file__).resolve().parent
WORKER_FILE = APP_DIR / "process_worker.py"

CURRENT_OS = platform.system()
IS_LINUX = CURRENT_OS == "Linux"


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .subtitle {
        color: #6b7280;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }

    .small-note {
        color: #6b7280;
        font-size: 0.9rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def run_worker(mode, timeout=10):
    """
    Run the separate process worker.

    Keeping process creation outside the Streamlit server itself
    makes the demonstration safer and more reliable.
    """

    if not WORKER_FILE.exists():
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Missing file: {WORKER_FILE.name}",
            "returncode": -1,
        }

    try:
        result = subprocess.run(
            [
                sys.executable,
                str(WORKER_FILE),
                mode
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "returncode": result.returncode,
        }

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "stdout": "",
            "stderr": "The process demonstration timed out.",
            "returncode": -1,
        }

    except OSError as error:

        return {
            "success": False,
            "stdout": "",
            "stderr": str(error),
            "returncode": -1,
        }


def parse_output(output):
    """
    Convert KEY=VALUE output from the worker
    into a Python dictionary.
    """

    data = {}

    for line in output.splitlines():

        if "=" in line:

            key, value = line.split("=", 1)

            data[key.strip()] = value.strip()

    return data


def display_process_result(result):
    """
    Display the result of the process demonstration.
    """

    if not result["success"]:

        st.error("The process demonstration could not be completed.")

        if result["stderr"]:
            st.code(
                result["stderr"],
                language="text"
            )

        return

    data = parse_output(result["stdout"])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Parent PID",
            data.get("PARENT_PID", "N/A")
        )

    with col2:
        st.metric(
            "Child PID",
            data.get("CHILD_PID", "N/A")
        )

    with col3:
        st.metric(
            "Exit Code",
            result["returncode"]
        )

    if data.get("METHOD"):

        st.success(data["METHOD"])

    if result["stdout"]:

        with st.expander("View process output"):

            st.code(
                result["stdout"],
                language="text"
            )


def show_flow(title, steps):
    """
    Display a simple process creation flow.
    """

    st.subheader(title)

    for index, step in enumerate(steps):

        st.markdown(
            f"**{index + 1}.** `{step}`"
        )

        if index < len(steps) - 1:

            st.markdown("↓")


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("🧭 Navigation")

    st.markdown(
        """
        ### Question 76

        **Compare process creation mechanisms in Linux
        and Windows operating systems.**
        """
    )

    st.divider()

    st.subheader("💻 Current System")

    st.write(f"**Operating System:** {CURRENT_OS}")

    st.write(
        f"**Python:** {platform.python_version()}"
    )

    st.write(
        f"**Architecture:** {platform.machine()}"
    )

    st.divider()

    st.subheader("🔑 Key Terms")

    st.markdown(
        """
        - **PID** — Process ID
        - **PPID** — Parent Process ID
        - **fork()** — Creates a child process
        - **exec()** — Replaces process image
        - **CreateProcess()** — Windows process-creation API
        - **wait()** — Parent waits for child
        """
    )


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">'
    '🖥️ Process Creation: Linux vs Windows'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Operating Systems Digital Assignment • Question 76'
    '</div>',
    unsafe_allow_html=True
)

st.info(
    "Explore the concepts, run a real child-process demonstration, "
    "compare Linux and Windows, and test yourself with the viva quiz."
)


# ============================================================
# CURRENT SYSTEM INFORMATION
# ============================================================

st.header("🖥️ Current System")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Operating System",
        CURRENT_OS
    )

with col2:

    st.metric(
        "Streamlit PID",
        os.getpid()
    )

with col3:

    st.metric(
        "Parent PID",
        os.getppid()
    )

with col4:

    st.metric(
        "Python Version",
        platform.python_version()
    )


st.divider()


# ============================================================
# TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📚 Concepts",
        "⚡ Live Demo",
        "🔄 Comparison",
        "🌳 Process Flow",
        "🎯 Viva Quiz",
    ]
)


# ============================================================
# TAB 1 — CONCEPTS
# ============================================================

with tab1:

    st.header("📚 Process Creation Concepts")

    linux_col, windows_col = st.columns(2)

    # --------------------------------------------------------
    # LINUX
    # --------------------------------------------------------

    with linux_col:

        st.subheader("🐧 Linux / Unix")

        st.markdown(
            """
            Linux traditionally uses **`fork()`** and **`exec()`**
            as separate operations.

            **fork()**
            - Creates a child process.
            - The child receives its own PID.
            - The child initially inherits a logical copy of
              the parent's process state.

            **exec()**
            - Replaces the current process image.
            - The process keeps its PID while running the new program.

            **wait()/waitpid()**
            - Allows the parent to wait for the child.
            - Helps the parent collect the child's termination status.
            """
        )

        st.code(
            """
Parent Process
      |
    fork()
      |
      +---------------- Parent continues
      |
      +---------------- Child
                          |
                        exec()
                          |
                    New Program
            """,
            language="text"
        )

    # --------------------------------------------------------
    # WINDOWS
    # --------------------------------------------------------

    with windows_col:

        st.subheader("🪟 Windows")

        st.markdown(
            """
            Windows normally uses the **`CreateProcess()` API**
            to create a new process.

            **CreateProcess()**
            - Creates a new process.
            - Creates its primary thread.
            - Specifies the program to execute.
            - Returns information/handles that the parent can use.

            Windows does not normally use the Unix `fork()` model.
            """
        )

        st.code(
            """
Parent Process
      |
CreateProcess()
      |
      +---------------- Parent continues
      |
      +---------------- New Process
                          |
                    Primary Thread
            """,
            language="text"
        )

    st.divider()

    st.subheader("💡 Main Concept")

    st.success(
        "Linux traditionally separates process creation and program "
        "replacement using fork() and exec(), while Windows commonly "
        "uses CreateProcess() to create the process and start the "
        "specified program."
    )

    with st.expander("🔎 Technical Note"):

        st.write(
            "fork() + exec() is the classic Unix/Linux process-creation "
            "model. Modern Linux also provides other mechanisms such as "
            "clone() and posix_spawn(), so fork()+exec() is important "
            "but is not the only process-creation mechanism."
        )


# ============================================================
# TAB 2 — LIVE DEMO
# ============================================================

with tab2:

    st.header("⚡ Live Process Creation Demonstration")

    st.write(
        "The application launches a separate helper program. "
        "This prevents fork() from directly duplicating the "
        "Streamlit server process."
    )

    linux_col, windows_col = st.columns(2)

    # --------------------------------------------------------
    # LINUX DEMO
    # --------------------------------------------------------

    with linux_col:

        st.subheader("🐧 Linux: fork() + exec()")

        if not IS_LINUX:

            st.warning(
                "The real fork() demonstration requires the "
                "Streamlit server to run on Linux."
            )

        if st.button(
            "▶ Run Linux fork + exec Demo",
            use_container_width=True,
            disabled=not IS_LINUX
        ):

            with st.spinner(
                "Creating Linux child process..."
            ):

                result = run_worker("linux")

            display_process_result(result)

    # --------------------------------------------------------
    # WINDOWS DEMO
    # --------------------------------------------------------

    with windows_col:

        st.subheader("🪟 Windows: Process Creation")

        st.write(
            "When this application runs on Windows, Python's "
            "subprocess mechanism uses the native Windows "
            "process-creation facilities underneath."
        )

        if CURRENT_OS == "Windows":

            if st.button(
                "▶ Run Windows Process Demo",
                use_container_width=True
            ):

                with st.spinner(
                    "Creating Windows child process..."
                ):

                    result = run_worker("windows")

                display_process_result(result)

        else:

            st.info(
                "Run this application on Windows to demonstrate "
                "the Windows process-creation mechanism directly."
            )

    st.divider()

    st.subheader("🔎 What happens?")

    st.markdown(
        """
        ```text
        Streamlit Parent
               │
               │ launches helper
               ▼
        Child Process
               │
               ├── gets its own PID
               │
               ├── reports its PPID
               │
               └── exits
                       │
                       ▼
                Parent receives result
        ```
        """
    )

    st.caption(
        "The child process is intentionally short-lived so that "
        "the demonstration does not leave unnecessary processes running."
    )


# ============================================================
# TAB 3 — COMPARISON
# ============================================================

with tab3:

    st.header("🔄 Linux vs Windows Comparison")

    comparison = {
        "Feature": [
            "Typical creation model",
            "Main API",
            "How child is created",
            "Loading another program",
            "Process identity",
            "Parent-child handling",
            "Waiting for child"
        ],

        "🐧 Linux": [
            "fork() + exec()",
            "fork(), exec(), wait()/waitpid()",
            "fork() creates a child",
            "exec() replaces process image",
            "PID / PPID",
            "PID-based process hierarchy",
            "wait() / waitpid()"
        ],

        "🪟 Windows": [
            "CreateProcess()",
            "CreateProcess()",
            "Creates a new process",
            "Program specified during creation",
            "Process ID + handles",
            "Process/thread handles",
            "WaitForSingleObject()"
        ]
    }

    st.table(comparison)

    st.divider()

    st.subheader("⭐ One-Line Viva Answer")

    st.code(
        "Linux commonly uses fork() to create a child and "
        "exec() to load another program, whereas Windows "
        "commonly uses CreateProcess() to create a new process "
        "and start the specified program.",
        language="text"
    )


# ============================================================
# TAB 4 — PROCESS FLOW
# ============================================================

with tab4:

    st.header("🌳 Process Creation Flow")

    linux_col, windows_col = st.columns(2)

    with linux_col:

        show_flow(
            "🐧 Linux",
            [
                "Parent Process",
                "fork()",
                "Parent + Child",
                "Child calls exec()",
                "New Program Image",
                "Child exits",
                "Parent calls wait()/waitpid()"
            ]
        )

    with windows_col:

        show_flow(
            "🪟 Windows",
            [
                "Parent Process",
                "CreateProcess()",
                "New Process + Primary Thread",
                "Specified Program Starts",
                "Child Process Runs",
                "Child exits",
                "Parent waits using Windows wait API"
            ]
        )

    st.divider()

    st.subheader("🔢 PID and PPID")

    st.markdown(
        """
        Every process has a **PID (Process ID)**.

        In Unix/Linux, a child process can identify its parent
        using its **PPID (Parent Process ID)**.

        Example:

        ```text
        Parent
        PID = 5000
            |
            +------ Child
                   PID  = 5100
                   PPID = 5000
        ```
        """
    )

    st.divider()

    st.subheader("🧠 Remember This")

    st.info(
        "fork() = create a child\n\n"
        "exec() = replace the program being executed\n\n"
        "CreateProcess() = Windows process creation"
    )


# ============================================================
# TAB 5 — VIVA QUIZ
# ============================================================

with tab5:

    st.header("🎯 Viva Quiz")

    st.write(
        "Type your answer and reveal the reference answer."
    )

    questions = [

        (
            "What is a process?",
            "A process is a program in execution together with "
            "its execution state and allocated resources.",
            ["program", "execution"]
        ),

        (
            "What does fork() do?",
            "On Unix/Linux, fork() creates a new child process "
            "from the calling process.",
            ["child", "process", "fork"]
        ),

        (
            "What does exec() do?",
            "exec() replaces the current process image with "
            "another program.",
            ["replace", "process", "image"]
        ),

        (
            "What is CreateProcess()?",
            "CreateProcess() is a Windows API used to create "
            "a new process and its primary thread.",
            ["windows", "process", "createprocess"]
        ),

        (
            "What is PID?",
            "PID stands for Process ID and identifies a process.",
            ["process", "id"]
        ),

        (
            "What is PPID?",
            "PPID stands for Parent Process ID and identifies "
            "the parent of a process on Unix/Linux.",
            ["parent", "process", "id"]
        ),

        (
            "Does Windows normally use fork()?",
            "No. Windows normally uses CreateProcess() rather "
            "than the Unix fork() model.",
            ["no", "createprocess"]
        ),

        (
            "Why is fork() often followed by exec()?",
            "fork() creates the child, while exec() allows "
            "that child to run a different program.",
            ["fork", "exec", "child"]
        ),

        (
            "What is the main difference between Linux and Windows process creation?",
            "Linux traditionally separates process creation and "
            "program replacement using fork() and exec(), while "
            "Windows commonly uses CreateProcess().",
            ["linux", "windows", "fork", "exec", "createprocess"]
        )
    ]

    for number, (question, answer, keywords) in enumerate(
        questions,
        start=1
    ):

        with st.expander(
            f"{number}. {question}"
        ):

            user_answer = st.text_area(
                "Your Answer",
                key=f"answer_{number}",
                placeholder="Type your answer here..."
            )

            if st.button(
                "Check Answer",
                key=f"check_{number}"
            ):

                if not user_answer.strip():

                    st.warning(
                        "Please enter an answer first."
                    )

                else:

                    answer_lower = user_answer.lower()

                    matched = sum(
                        word in answer_lower
                        for word in keywords
                    )

                    st.markdown(
                        "### 📖 Reference Answer"
                    )

                    st.write(answer)

                    if matched >= max(
                        1,
                        len(keywords) // 2
                    ):

                        st.success(
                            "✅ Good! Your answer contains "
                            "the important concepts."
                        )

                    else:

                        st.warning(
                            "⚠️ Your answer is missing some "
                            "important concepts. Review the "
                            "reference answer."
                        )

    st.divider()

    st.info(
        "🎓 Viva shortcut: Linux → fork() + exec() | "
        "Windows → CreateProcess()"
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Operating Systems Digital Assignment • "
    "Process Creation Mechanisms • "
    "Interactive Streamlit Demonstration"
)