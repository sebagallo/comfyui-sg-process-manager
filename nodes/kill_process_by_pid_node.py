import os
import signal
import subprocess
from comfy.comfy_types.node_typing import IO

class KillProcessByPidNode:
    """
    ComfyUI node to terminate or kill a process by its PID.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": (IO.ANY,),
                "pid": ("INT", {"default": 0}),
            },
            "optional": {
                "force_kill": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = (IO.ANY, "BOOLEAN", "STRING")
    RETURN_NAMES = ("trigger", "success", "status")

    FUNCTION = "kill_process_by_pid"
    CATEGORY = "Process Management"

    def kill_process_by_pid(self, trigger, pid, force_kill=False):
        """
        Kill or terminate a process by its PID.
        """
        try:
            if os.name == 'nt':  # Windows
                cmd = ['taskkill', '/PID', str(pid)]
                if force_kill:
                    cmd.append('/F')
                else:
                    cmd.append('/T')  # Terminate process tree
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    return (trigger, True, "Process killed successfully")
                else:
                    error_msg = result.stderr.strip() or "Failed to kill process"
                    return (trigger, False, error_msg)
            else:  # Unix-like systems
                sig = signal.SIGKILL if force_kill else signal.SIGTERM
                os.kill(pid, sig)
                return (trigger, True, "Process killed successfully")
        except ProcessLookupError:
            return (trigger, False, "Process not found")
        except Exception as e:
            return (trigger, False, f"Error: {str(e)}")
