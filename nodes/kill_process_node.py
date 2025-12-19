from ..process_manager import ProcessManager
from comfy.comfy_types.node_typing import IO

class KillProcessNode:
    """
    ComfyUI node to terminate or kill a subprocess managed globally.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": (IO.ANY,),
                "process_key": ("STRING", {"default": "my_process"}),
            },
            "optional": {
                "force_kill": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = (IO.ANY, "BOOLEAN", "STRING")
    RETURN_NAMES = ("trigger", "success", "status")

    FUNCTION = "kill_process"
    CATEGORY = "Process Management"

    def kill_process(self, trigger, process_key, force_kill=False):
        """
        Kill or terminate a process by its key.
        """
        # Kill the process
        success, message = ProcessManager.kill_process(process_key, force_kill)

        return (trigger, success, message)
