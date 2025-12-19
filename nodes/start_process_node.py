from ..process_manager import ProcessManager
from comfy.comfy_types.node_typing import IO

class StartProcessNode:
    """
    ComfyUI node to start a subprocess and manage it globally.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": (IO.ANY,),
                "process_key": ("STRING", {"default": "my_process"}),
                "command": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "args": ("STRING", {"multiline": True, "default": ""}),
                "cwd": ("STRING", {"multiline": True, "default": ""}),
                "buffer_size": ("INT", {"default": 1024, "min": 1, "max": 1048576}),
                "trigger_phrase": ("STRING", {"default": ""}),
                "print_output": ("BOOLEAN", {"default": False}),
                "post_start_wait_ms": ("INT", {"default": 500, "min": 0, "max": 30000}),
                "trigger_timeout": ("FLOAT", {"default": 10.0, "min": 0.1, "max": 300.0}),
            }
        }

    RETURN_TYPES = (IO.ANY, "INT", "STRING")
    RETURN_NAMES = ("trigger", "pid", "status")

    FUNCTION = "start_process"
    CATEGORY = "Process Management"

    def start_process(self, trigger, process_key, command, args="", cwd="", buffer_size=1024, trigger_phrase="", print_output=False, post_start_wait_ms=500, trigger_timeout=10.0):
        """
        Start a process with the given parameters.
        Output is always captured and buffered. Use print_output to also display in console.
        """
        # Parse args from multiline string (replace newlines with spaces, split on spaces)
        args_list = [arg for arg in args.replace("\n", " ").split() if arg] if args else []

        # Prepare trigger phrase (empty string means no trigger)
        trigger_phrase = trigger_phrase.strip() if trigger_phrase else None

        # Start the process
        success, result = ProcessManager.start_process(
            process_key,
            command,
            args_list,
            cwd if cwd else None,
            buffer_size,
            trigger_phrase,
            print_output,
            post_start_wait_ms,
            trigger_timeout
        )

        if success:
            pid = result
            status = "Process started successfully"
            if trigger_phrase:
                status += f" (waited for trigger: '{trigger_phrase}' with {trigger_timeout}s timeout)"
            if post_start_wait_ms > 0:
                status += f" (waited {post_start_wait_ms}ms after start)"
        else:
            pid = 0
            status = result

        return (trigger, pid, status)
