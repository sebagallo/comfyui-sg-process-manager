from ..process_manager import ProcessManager

class StartProcessNode:
    """
    ComfyUI node to start a subprocess and manage it globally.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": ("*",),
                "process_key": ("STRING", {"default": "my_process"}),
                "command": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "args": ("STRING", {"multiline": True, "default": ""}),
                "cwd": ("STRING", {"multiline": True, "default": ""}),
            }
        }

    RETURN_TYPES = ("*", "INT", "STRING")
    RETURN_NAMES = ("trigger", "pid", "status")

    FUNCTION = "start_process"
    CATEGORY = "Process Management"

    def start_process(self, trigger, process_key, command, args="", cwd=""):
        """
        Start a process with the given parameters.
        """
        # Parse args from multiline string (replace newlines with spaces, split on spaces)
        args_list = [arg for arg in args.replace("\n", " ").split() if arg] if args else []

        # Start the process
        success, result = ProcessManager.start_process(
            process_key,
            command,
            args_list,
            cwd if cwd else None
        )

        if success:
            pid = result
            status = "Process started successfully"
        else:
            pid = 0
            status = result

        return (trigger, pid, status)
