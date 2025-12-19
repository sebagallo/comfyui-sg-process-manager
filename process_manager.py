import subprocess
import atexit
import os
import threading
import time
import sys
from collections import deque
import select

class CircularBuffer:
    def __init__(self, max_bytes):
        self.max_bytes = max_bytes
        self.buffer = bytearray()
        self.lock = threading.Lock()

    def append(self, data):
        with self.lock:
            self.buffer.extend(data)
            if len(self.buffer) > self.max_bytes:
                excess = len(self.buffer) - self.max_bytes
                self.buffer = self.buffer[excess:]

    def get_data(self):
        with self.lock:
            return bytes(self.buffer)

    def contains(self, substring):
        with self.lock:
            return substring.encode() in self.buffer

class ProcessManager:
    """
    Global process manager for handling subprocesses in ComfyUI nodes.
    Stores processes by key for easy management.
    """
    processes = {}  # key -> Popen object
    buffers = {}    # key -> CircularBuffer
    trigger_events = {}  # key -> threading.Event
    reader_threads = {}  # key -> Thread
    print_queue = deque()  # Queue for async printing: (is_stderr, data)
    print_thread = None  # Single print thread for all processes

    @classmethod
    def _cleanup_process_resources(cls, key):
        """Clean up resources associated with a process."""
        if key in cls.processes:
            del cls.processes[key]
        if key in cls.buffers:
            del cls.buffers[key]
        if key in cls.trigger_events:
            del cls.trigger_events[key]
        if key in cls.reader_threads:
            del cls.reader_threads[key]

    @classmethod
    def _output_reader(cls, key, proc, buffer, trigger_phrase, trigger_event, print_output=False):
        """Background thread to read process output."""
        try:
            # Make pipes non-blocking
            if proc.stdout:
                os.set_blocking(proc.stdout.fileno(), False)
            if proc.stderr:
                os.set_blocking(proc.stderr.fileno(), False)

            while proc.poll() is None:
                data_read = False

                # Read from stdout
                if proc.stdout:
                    try:
                        data = proc.stdout.read(1024)
                        if data:
                            buffer.append(data)
                            if print_output:
                                cls.print_queue.append((False, data))  # False for stdout
                            data_read = True
                            if trigger_phrase and not trigger_event.is_set() and buffer.contains(trigger_phrase):
                                trigger_event.set()
                    except BlockingIOError:
                        pass  # No data available, continue

                # Read from stderr
                if proc.stderr:
                    try:
                        data = proc.stderr.read(1024)
                        if data:
                            buffer.append(data)
                            if print_output:
                                cls.print_queue.append((True, data))  # True for stderr
                            data_read = True
                            if trigger_phrase and not trigger_event.is_set() and buffer.contains(trigger_phrase):
                                trigger_event.set()
                    except BlockingIOError:
                        pass  # No data available, continue

                # If no data was read this iteration, sleep briefly
                if not data_read:
                    time.sleep(0.01)

        except Exception as e:
            print(f"Error in output reader for {key}: {e}")
        finally:
            # Close pipes
            if proc.stdout:
                proc.stdout.close()
            if proc.stderr:
                proc.stderr.close()

    @classmethod
    def _print_worker(cls):
        """Background thread to handle asynchronous printing."""
        while True:
            try:
                if cls.print_queue:
                    is_stderr, data = cls.print_queue.popleft()
                    stream = sys.stderr if is_stderr else sys.stdout
                    stream.write(data.decode('utf-8', errors='replace'))
                else:
                    time.sleep(0.01)  # Brief sleep when queue is empty
            except Exception as e:
                print(f"Error in print worker: {e}")
                time.sleep(0.1)  # Sleep longer on error

    @classmethod
    def start_process(cls, key, command, args=None, cwd=None, buffer_size=1024, trigger_phrase=None, print_output=False, post_start_wait_ms=500, trigger_timeout=10.0):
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

            # Always capture output for buffering and trigger detection
            proc = subprocess.Popen(
                cmd,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=0  # Unbuffered
            )

            # Initialize buffer and trigger event
            buffer = CircularBuffer(buffer_size)
            cls.buffers[key] = buffer
            trigger_event = threading.Event()
            cls.trigger_events[key] = trigger_event

            # Start print thread if printing is enabled and not already started
            if print_output and cls.print_thread is None:
                cls.print_thread = threading.Thread(target=cls._print_worker, daemon=True)
                cls.print_thread.start()

            # Start output reader thread
            reader_thread = threading.Thread(
                target=cls._output_reader,
                args=(key, proc, buffer, trigger_phrase, trigger_event, print_output),
                daemon=True
            )
            reader_thread.start()
            cls.reader_threads[key] = reader_thread

            # Wait for trigger if specified
            if trigger_phrase:
                # Wait for trigger with configurable timeout
                if not trigger_event.wait(timeout=trigger_timeout):
                    cls.kill_process(key, force=True)
                    return False, f"Trigger phrase '{trigger_phrase}' not found within {trigger_timeout} seconds"

             # Wait after process start
            if post_start_wait_ms > 0:
                time.sleep(post_start_wait_ms / 1000.0)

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

            # Cleanup resources
            cls._cleanup_process_resources(key)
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
