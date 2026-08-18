import os
import sys
import time


def linux_demo():
    """
    Demonstrates the classic Linux:
        fork() -> child -> exec()
    """

    parent_pid = os.getpid()

    pid = os.fork()

    if pid == 0:
        # ----------------------------------------------------
        # CHILD PROCESS
        # ----------------------------------------------------

        # Replace this child process with the same Python
        # program running in "linux_child" mode.
        os.execv(
            sys.executable,
            [
                sys.executable,
                __file__,
                "linux_child",
                str(parent_pid)
            ]
        )

    else:
        # ----------------------------------------------------
        # PARENT PROCESS
        # ----------------------------------------------------

        _, status = os.waitpid(pid, 0)

        print("METHOD=Linux: fork() + exec()")
        print(f"PARENT_PID={parent_pid}")
        print(f"CHILD_PID={pid}")
        print(f"CHILD_EXIT_STATUS={status}")


def linux_child(parent_pid):
    """
    Code executed after exec().
    """

    print("CHILD_PROCESS=Linux child after exec()")
    print(f"PARENT_PID={parent_pid}")
    print(f"CHILD_PID={os.getpid()}")

    time.sleep(1)

    sys.exit(0)


def windows_demo():
    """
    Demonstrates process creation through Python subprocess.

    When this script is run on Windows, Python's subprocess
    implementation uses the Windows process-creation mechanism
    underneath, including CreateProcess().
    """

    print("METHOD=Windows process creation via subprocess")
    print(f"PARENT_PID={os.getpid()}")

    child = os.spawnv(
        os.P_NOWAIT,
        sys.executable,
        [
            sys.executable,
            __file__,
            "windows_child"
        ]
    )

    print(f"CHILD_PID={child}")

    # Wait for child to finish.
    os.waitpid(child, 0)


def windows_child():
    """
    Code executed by the Windows-style child.
    """

    print("CHILD_PROCESS=New child process")
    print(f"CHILD_PID={os.getpid()}")

    time.sleep(1)


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    mode = sys.argv[1] if len(sys.argv) > 1 else ""

    if mode == "linux":
        linux_demo()

    elif mode == "linux_child":

        parent = sys.argv[2]

        linux_child(parent)

    elif mode == "windows":
        windows_demo()

    elif mode == "windows_child":
        windows_child()

    else:
        print("Unknown mode.")
        sys.exit(1)