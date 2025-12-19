import subprocess
import atexit
import os

class ProcessManager:
    """
    Global process manager for handling subprocesses in ComfyUI nodes.
    Stores processes by key for easy management.
    """
    processes = {}  # key -> Popen object

    @classmethod
    def start_process(cls, key, command, args=None, cwd=None):
        """
        Start a new process with the given key.
        Returns (success: bool, message: str or pid: int)
        """
        if key in cls.processes:
            return False, "Process with this key is already running"

        try:
            # Build command list
            cmd = [command]
            if args:
                cmd.extend(args)

            # Start process without capturing output
            proc = subprocess.Popen(cmd, cwd=cwd)

            cls.processes[key] = proc

            return True, proc.pid

        except Exception as e:
            return False, f"Failed to start process: {str(e)}"

    @classmethod
    def kill_process(cls, key, force=False):
        """
        Terminate or kill a process by key.
        Returns (success: bool, message: str)
        """
        if key not in cls.processes:
            return False, "Process not found"

        proc = cls.processes[key]

        try:
            if force:
                proc.kill()
                message = "Process force killed"
            else:
                proc.terminate()
                message = "Process terminated"

            # Wait for process to end
            try:
                proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                message = "Process force killed after timeout"

            del cls.processes[key]
            return True, message

        except Exception as e:
            return False, f"Failed to kill process: {str(e)}"

    @classmethod
    def get_process_keys(cls):
        """
        Get list of all managed process keys.
        """
        return list(cls.processes.keys())

    @classmethod
    def kill_all_processes(cls):
        """
        Kill all managed processes.
        Returns (success: bool, message: str)
        """
        count = len(cls.processes)
        if count == 0:
            return True, "No processes to kill"

        cls.cleanup_all()
        return True, f"Force killed {count} processes"

    @classmethod
    def is_running(cls, key):
        """
        Check if a process is still running.
        """
        if key not in cls.processes:
            return False
        proc = cls.processes[key]
        return proc.poll() is None

    @classmethod
    def cleanup_all(cls):
        """
        Cleanup all running processes on exit.
        """
        for key in list(cls.processes.keys()):
            cls.kill_process(key, force=True)

# Register cleanup on exit
atexit.register(ProcessManager.cleanup_all)
