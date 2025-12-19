import os
import subprocess
from comfy.comfy_types.node_typing import IO

class KillProcessByNameNode:
    """
    ComfyUI node to terminate or kill processes by name.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": (IO.ANY,),
                "name": ("STRING", {"default": ""}),
            },
            "optional": {
                "force_kill": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = (IO.ANY, "BOOLEAN", "STRING")
    RETURN_NAMES = ("trigger", "success", "status")

    FUNCTION = "kill_process_by_name"
    CATEGORY = "Process Management"

    def kill_process_by_name(self, trigger, name, force_kill=False):
        """
        Kill or terminate processes by name.
        """
        try:
            if os.name == 'nt':  # Windows
                cmd = ['taskkill', '/IM', name]
                if force_kill:
                    cmd.append('/F')
                else:
                    cmd.append('/T')  # Terminate process tree
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    return (trigger, True, "Processes killed successfully")
                else:
                    error_msg = result.stderr.strip() or "Failed to kill processes"
                    return (trigger, False, error_msg)
            else:  # Unix-like systems
                cmd = ['pkill']
                if force_kill:
                    cmd.append('-9')
                else:
                    cmd.append('-TERM')
                cmd.append(name)
                result = subprocess.run(cmd, capture_output=True, text=True)
                # pkill returns 0 if processes were killed, 1 if no processes found
                if result.returncode in [0, 1]:
                    return (trigger, True, "Processes killed successfully")
                else:
                    error_msg = result.stderr.strip() or "Failed to kill processes"
                    return (trigger, False, error_msg)
        except Exception as e:
            return (trigger, False, f"Error: {str(e)}")
