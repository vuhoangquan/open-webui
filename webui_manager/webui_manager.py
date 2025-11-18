#!/usr/bin/env python3
"""
Open WebUI Manager
A GUI application to manage Open WebUI with conda activation, log display, and interrupt functionality.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
import queue
import os
import signal
import sys
from datetime import datetime


class OpenWebUIManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Open WebUI Manager")
        self.root.geometry("800x600")
        
        # Process management
        self.process = None
        self.log_queue = queue.Queue()
        self.is_running = False
        
        # Default conda environment name
        self.conda_env = "open-webui"
        
        self.setup_ui()
        self.start_log_processor()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Environment input
        ttk.Label(main_frame, text="Conda Environment:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.env_var = tk.StringVar(value=self.conda_env)
        env_entry = ttk.Entry(main_frame, textvariable=self.env_var, width=20)
        env_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 5), padx=(10, 0))
        
        # Control buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)
        button_frame.columnconfigure(3, weight=1)
        
        # Start button
        self.start_btn = ttk.Button(button_frame, text="Start Open WebUI", command=self.start_webui)
        self.start_btn.grid(row=0, column=0, padx=(0, 3), sticky=(tk.W, tk.E))
        
        # Stop button
        self.stop_btn = ttk.Button(button_frame, text="Stop (Ctrl+C)", command=self.stop_webui, state="disabled")
        self.stop_btn.grid(row=0, column=1, padx=3, sticky=(tk.W, tk.E))
        
        # Emergency stop button
        emergency_btn = ttk.Button(button_frame, text="Emergency Stop", command=self.emergency_stop)
        emergency_btn.grid(row=0, column=2, padx=3, sticky=(tk.W, tk.E))
        
        # Clear logs button
        clear_btn = ttk.Button(button_frame, text="Clear Logs", command=self.clear_logs)
        clear_btn.grid(row=0, column=3, padx=(3, 0), sticky=(tk.W, tk.E))
        
        # Status label
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, foreground="green")
        status_label.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        
        # Log display
        log_frame = ttk.LabelFrame(main_frame, text="Logs", padding="5")
        log_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame, 
            wrap=tk.WORD, 
            width=80, 
            height=25,
            font=("Consolas", 9)
        )
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def kill_openwebui_processes(self):
        """Kill any running open-webui processes (Windows helper)"""
        if os.name != 'nt':
            return False
            
        try:
            # Find all open-webui processes
            result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe', '/FO', 'CSV'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                killed_any = False
                
                for line in lines[1:]:  # Skip header
                    if line.strip() and 'python.exe' in line:
                        # Parse CSV line to get PID
                        parts = line.split('","')
                        if len(parts) >= 2:
                            try:
                                pid = parts[1].strip('"')
                                # Check if this python process is running open-webui
                                cmd_result = subprocess.run(['wmic', 'process', 'where', f'ProcessId={pid}', 
                                                           'get', 'CommandLine', '/format:value'], 
                                                          capture_output=True, text=True, timeout=5)
                                if 'open-webui' in cmd_result.stdout.lower():
                                    self.log_message(f"Found open-webui process PID: {pid}", "INFO")
                                    subprocess.run(['taskkill', '/F', '/PID', pid], 
                                                 capture_output=True, timeout=5)
                                    self.log_message(f"Killed open-webui process PID: {pid}", "INFO")
                                    killed_any = True
                            except Exception as e:
                                self.log_message(f"Error checking/killing process: {e}", "WARNING")
                                
                return killed_any
        except Exception as e:
            self.log_message(f"Error in kill_openwebui_processes: {e}", "WARNING")
            return False
        
    def log_message(self, message, level="INFO"):
        """Add a message to the log queue"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {level}: {message}\n"
        self.log_queue.put(formatted_message)
        
    def start_log_processor(self):
        """Start the log processor thread"""
        def process_logs():
            while True:
                try:
                    message = self.log_queue.get(timeout=0.1)
                    self.root.after(0, self.display_log_message, message)
                except queue.Empty:
                    continue
                    
        log_thread = threading.Thread(target=process_logs, daemon=True)
        log_thread.start()
        
    def display_log_message(self, message):
        """Display a message in the log text widget"""
        self.log_text.insert(tk.END, message)
        self.log_text.see(tk.END)
        
    def clear_logs(self):
        """Clear the log display"""
        self.log_text.delete(1.0, tk.END)
        self.log_message("Logs cleared")
        
    def start_webui(self):
        """Start the Open WebUI server"""
        if self.is_running:
            messagebox.showwarning("Warning", "Open WebUI is already running!")
            return
            
        env_name = self.env_var.get().strip()
        if not env_name:
            messagebox.showerror("Error", "Please enter a conda environment name!")
            return
            
        self.log_message(f"Starting Open WebUI with conda environment: {env_name}")
        self.log_message("Setting up Unicode encoding support...")
        self.status_var.set("Starting...")
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        # Start the process in a separate thread
        start_thread = threading.Thread(target=self._run_webui, args=(env_name,))
        start_thread.daemon = True
        start_thread.start()
        
    def _run_webui(self, env_name):
        """Run the WebUI process (called in separate thread)"""
        try:
            # For Windows, we need to use cmd to activate conda and run the command
            if os.name == 'nt':  # Windows
                # Set environment variables for Unicode support
                env = os.environ.copy()
                env['PYTHONIOENCODING'] = 'utf-8'
                env['PYTHONUTF8'] = '1'
                
                # Use the batch file for better encoding handling
                batch_file = os.path.join(os.path.dirname(__file__), 'start_webui.bat')
                if os.path.exists(batch_file):
                    cmd = f'"{batch_file}" {env_name}'
                else:
                    # Fallback to direct command with encoding settings
                    cmd = f'chcp 65001 > nul && conda activate {env_name} && open-webui serve'
                
                self.process = subprocess.Popen(
                    cmd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1,
                    env=env,
                    encoding='utf-8',
                    errors='replace',
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
            else:  # Unix-like systems
                # Set environment variables for Unicode support
                env = os.environ.copy()
                env['PYTHONIOENCODING'] = 'utf-8'
                env['PYTHONUTF8'] = '1'
                
                # For Unix systems, use bash with conda initialization
                cmd = f'source $(conda info --base)/etc/profile.d/conda.sh && conda activate {env_name} && open-webui serve'
                
                self.process = subprocess.Popen(
                    cmd,
                    shell=True,
                    executable='/bin/bash',
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1,
                    env=env,
                    encoding='utf-8',
                    errors='replace',
                    preexec_fn=os.setsid
                )
            
            self.is_running = True
            self.root.after(0, lambda: self.status_var.set("Running - Open WebUI is active"))
            self.log_message("Open WebUI server started successfully")
            
            # Read output line by line
            while True:
                try:
                    output = self.process.stdout.readline()
                    if output == '' and self.process.poll() is not None:
                        break
                    if output:
                        # Handle potential encoding issues
                        try:
                            clean_output = output.strip()
                            self.log_message(clean_output, "SERVER")
                        except UnicodeError as unicode_err:
                            # If there's a Unicode error, log it and continue
                            self.log_message(f"Unicode encoding issue in server output: {unicode_err}", "WARNING")
                            # Try to decode with error handling
                            try:
                                clean_output = output.encode('utf-8', errors='replace').decode('utf-8').strip()
                                self.log_message(clean_output, "SERVER")
                            except Exception:
                                self.log_message("Server output contains unreadable characters", "WARNING")
                except Exception as read_err:
                    self.log_message(f"Error reading server output: {read_err}", "ERROR")
                    break
                    
        except FileNotFoundError:
            self.log_message("Error: conda or open-webui command not found. Please ensure they are installed and in PATH.", "ERROR")
            self.root.after(0, lambda: messagebox.showerror("Error", "conda or open-webui command not found!"))
        except Exception as e:
            self.log_message(f"Error starting Open WebUI: {str(e)}", "ERROR")
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to start Open WebUI: {str(e)}"))
        finally:
            self.is_running = False
            self.process = None
            self.root.after(0, self._on_process_end)
            
    def _on_process_end(self):
        """Handle process end (called on main thread)"""
        self.status_var.set("Stopped")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.log_message("Open WebUI server stopped")
        
    def stop_webui(self):
        """Stop the Open WebUI server (equivalent to Ctrl+C)"""
        if not self.is_running:
            messagebox.showwarning("Warning", "Open WebUI is not currently running!")
            return
            
        if not self.process:
            self.log_message("Process reference is None, resetting state...", "WARNING")
            self.is_running = False
            self.status_var.set("Stopped")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            return
            
        self.log_message("Stopping Open WebUI server...")
        self.status_var.set("Stopping...")
        
        try:
            if os.name == 'nt':  # Windows
                self.log_message("Attempting graceful shutdown...", "INFO")
                
                # Store process reference to avoid it becoming None
                process = self.process
                if not process:
                    self.log_message("Process reference is None, cannot stop", "ERROR")
                    return
                
                # Method 1: Try to terminate the process tree
                try:
                    import subprocess
                    # Use taskkill to terminate the process tree
                    subprocess.run(['taskkill', '/F', '/T', '/PID', str(process.pid)], 
                                 capture_output=True, timeout=5)
                    self.log_message("Process tree terminated with taskkill", "INFO")
                except Exception as e:
                    self.log_message(f"Taskkill failed: {e}", "WARNING")
                
                # Method 2: Try CTRL_C_EVENT
                try:
                    if process and process.poll() is None:  # Check if process is still running
                        process.send_signal(signal.CTRL_C_EVENT)
                        self.log_message("Sent CTRL_C_EVENT", "INFO")
                except Exception as e:
                    self.log_message(f"CTRL_C_EVENT failed: {e}", "WARNING")
                
                # Method 3: Try terminate()
                try:
                    if process and process.poll() is None:  # Check if process is still running
                        process.terminate()
                        self.log_message("Called process.terminate()", "INFO")
                except Exception as e:
                    self.log_message(f"process.terminate() failed: {e}", "WARNING")
                
                # Wait for process to end
                try:
                    if process:
                        process.wait(timeout=8)
                        self.log_message("Process ended gracefully", "INFO")
                except subprocess.TimeoutExpired:
                    # Force kill if it doesn't respond
                    self.log_message("Timeout reached, force killing...", "WARNING")
                    try:
                        if process and process.poll() is None:
                            process.kill()
                            process.wait(timeout=3)
                            self.log_message("Process force killed", "WARNING")
                    except Exception as e:
                        self.log_message(f"Force kill failed: {e}", "ERROR")
                except Exception as e:
                    self.log_message(f"Wait failed: {e}", "WARNING")
                        
            else:  # Unix-like systems
                self.log_message("Attempting graceful shutdown (Unix)...", "INFO")
                
                # Store process reference to avoid it becoming None
                process = self.process
                if not process:
                    self.log_message("Process reference is None, cannot stop", "ERROR")
                    return
                
                try:
                    # Send SIGINT (Ctrl+C equivalent) to the process group
                    if process and process.poll() is None:
                        os.killpg(os.getpgid(process.pid), signal.SIGINT)
                        self.log_message("Sent SIGINT to process group", "INFO")
                    
                    # Give it a moment to gracefully shutdown
                    try:
                        if process:
                            process.wait(timeout=8)
                            self.log_message("Process ended gracefully", "INFO")
                    except subprocess.TimeoutExpired:
                        # Force kill if it doesn't respond
                        self.log_message("Timeout reached, sending SIGTERM...", "WARNING")
                        if process and process.poll() is None:
                            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
                        try:
                            if process:
                                process.wait(timeout=3)
                                self.log_message("Process terminated with SIGTERM", "WARNING")
                        except subprocess.TimeoutExpired:
                            self.log_message("Force killing with SIGKILL...", "ERROR")
                            if process and process.poll() is None:
                                os.killpg(os.getpgid(process.pid), signal.SIGKILL)
                                process.wait(timeout=2)
                            
                except Exception as e:
                    self.log_message(f"Unix termination failed: {e}", "ERROR")
                    try:
                        if process and process.poll() is None:
                            process.terminate()
                            process.wait(timeout=3)
                    except Exception as te:
                        self.log_message(f"Terminate fallback failed: {te}", "ERROR")
                        try:
                            if process and process.poll() is None:
                                process.kill()
                        except Exception as ke:
                            self.log_message(f"Kill fallback failed: {ke}", "ERROR")
                        
        except Exception as e:
            self.log_message(f"Error stopping process: {str(e)}", "ERROR")
            messagebox.showerror("Error", f"Failed to stop process: {str(e)}")
        finally:
            # Ensure cleanup
            try:
                process = self.process  # Get current process reference
                if process and process.poll() is None:
                    self.log_message("Process still running, forcing cleanup...", "WARNING")
                    process.kill()
                    process.wait(timeout=2)
            except Exception as cleanup_error:
                self.log_message(f"Cleanup error: {cleanup_error}", "WARNING")
            
            # As a last resort on Windows, try to find and kill any open-webui processes
            if os.name == 'nt':
                try:
                    killed = self.kill_openwebui_processes()
                    if killed:
                        self.log_message("Killed remaining open-webui processes", "INFO")
                except Exception as e:
                    self.log_message(f"Failed to kill remaining processes: {e}", "WARNING")
            
            # Reset state
            self.is_running = False
            self.process = None
            self.status_var.set("Stopped")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.log_message("Open WebUI server stop attempt completed")
            
    def emergency_stop(self):
        """Emergency stop - forcefully kill all open-webui processes"""
        result = messagebox.askyesno(
            "Emergency Stop", 
            "This will forcefully terminate ALL open-webui processes on your system.\n\n" +
            "Use this only if the normal stop doesn't work.\n\n" +
            "Continue?"
        )
        
        if not result:
            return
            
        self.log_message("EMERGENCY STOP: Searching for all open-webui processes...", "WARNING")
        
        try:
            if os.name == 'nt':  # Windows
                # Try to use the batch file first
                batch_file = os.path.join(os.path.dirname(__file__), 'stop_webui.bat')
                if os.path.exists(batch_file):
                    self.log_message("Using stop_webui.bat for emergency stop...", "INFO")
                    try:
                        result = subprocess.run([batch_file], capture_output=True, text=True, timeout=15)
                        self.log_message("Batch file stop completed", "INFO")
                        if result.stdout:
                            for line in result.stdout.split('\n'):
                                if line.strip():
                                    self.log_message(line.strip(), "INFO")
                    except Exception as e:
                        self.log_message(f"Batch file stop failed: {e}", "WARNING")
                        # Fall back to manual process killing
                        killed = self.kill_openwebui_processes()
                else:
                    # Manual process killing
                    killed = self.kill_openwebui_processes()
                
                # Also try to kill any processes with open-webui in the name
                try:
                    subprocess.run(['taskkill', '/F', '/IM', 'open-webui.exe'], 
                                 capture_output=True, timeout=5)
                    self.log_message("Attempted to kill open-webui.exe processes", "INFO")
                except Exception:
                    pass
                
                # Kill any uvicorn processes (Open WebUI uses uvicorn)
                try:
                    result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe', '/FO', 'CSV'], 
                                          capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        lines = result.stdout.split('\n')
                        for line in lines[1:]:
                            if line.strip() and 'python.exe' in line:
                                parts = line.split('","')
                                if len(parts) >= 2:
                                    try:
                                        pid = parts[1].strip('"')
                                        cmd_result = subprocess.run(['wmic', 'process', 'where', f'ProcessId={pid}', 
                                                                   'get', 'CommandLine', '/format:value'], 
                                                                  capture_output=True, text=True, timeout=5)
                                        if 'uvicorn' in cmd_result.stdout.lower():
                                            subprocess.run(['taskkill', '/F', '/PID', pid], 
                                                         capture_output=True, timeout=5)
                                            self.log_message(f"Killed uvicorn process PID: {pid}", "WARNING")
                                            killed = True
                                    except Exception:
                                        pass
                except Exception as e:
                    self.log_message(f"Error killing uvicorn processes: {e}", "WARNING")
                
                if killed:
                    self.log_message("Emergency stop completed - processes terminated", "WARNING")
                else:
                    self.log_message("Emergency stop completed - no processes found", "INFO")
                    
            else:  # Unix-like systems
                try:
                    # Kill processes with open-webui in command line
                    subprocess.run(['pkill', '-f', 'open-webui'], timeout=5)
                    subprocess.run(['pkill', '-f', 'uvicorn'], timeout=5)
                    self.log_message("Emergency stop completed (Unix)", "WARNING")
                except Exception as e:
                    self.log_message(f"Emergency stop failed (Unix): {e}", "ERROR")
                    
        except Exception as e:
            self.log_message(f"Emergency stop error: {e}", "ERROR")
            messagebox.showerror("Error", f"Emergency stop failed: {str(e)}")
        finally:
            # Reset state regardless
            self.is_running = False
            self.process = None
            self.status_var.set("Stopped")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.log_message("Emergency stop procedure completed")
            
    def on_closing(self):
        """Handle window closing event"""
        if self.is_running:
            result = messagebox.askyesno(
                "Confirm Exit", 
                "Open WebUI is still running. Do you want to stop it and exit?"
            )
            if result:
                if self.process:
                    self.stop_webui()
                # Give it a moment to clean up
                self.root.after(1000, self.root.destroy)
            # Don't exit if user chose "No"
        else:
            self.root.destroy()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = OpenWebUIManager(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        if app.is_running:
            app.stop_webui()
        root.destroy()


if __name__ == "__main__":
    main()