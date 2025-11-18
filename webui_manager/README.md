# Open WebUI Manager

A simple GUI application to manage Open WebUI with conda environment activation, real-time log display, and process control.

## Features

- **Conda Environment Activation**: Input field to specify conda environment name (defaults to "open-webui")
- **Start/Stop Control**: Start and stop Open WebUI server with proper process management
- **Real-time Logs**: Display server logs in real-time with timestamps
- **Interrupt Functionality**: Stop the server gracefully (equivalent to Ctrl+C)
- **Cross-platform**: Works on Windows, macOS, and Linux

## Requirements

- Python 3.6 or higher (uses only standard library modules)
- Conda package manager installed and available in PATH
- Open WebUI package installed in the specified conda environment

## Installation

1. Clone or download this folder
2. No additional Python packages required (uses only standard library)

## Usage

### Running the Application

```bash
cd webui_manager
python webui_manager.py
```

### Using the GUI

1. **Environment Setup**: 
   - Enter your conda environment name in the "Conda Environment" field (default: "open-webui")
   
2. **Starting Open WebUI**:
   - Click "Start Open WebUI" to activate the conda environment and run `open-webui serve`
   - The status will change to "Running" and logs will appear in real-time
   
3. **Viewing Logs**:
   - All server output is displayed in the logs area with timestamps
   - Use "Clear Logs" button to clear the log display
   
4. **Stopping the Server**:
   - Click "Stop (Ctrl+C)" to gracefully terminate the server
   - The application sends an interrupt signal equivalent to Ctrl+C
   
5. **Exiting**:
   - Close the window normally
   - If the server is running, you'll be prompted to stop it before exiting

## How It Works

### Conda Activation
The application uses shell commands to activate the conda environment:
- **Windows**: `conda activate {env_name} && open-webui serve`
- **Unix/Linux**: `source $(conda info --base)/etc/profile.d/conda.sh && conda activate {env_name} && open-webui serve`

### Process Management
- Uses `subprocess.Popen` with proper process group creation
- Captures both stdout and stderr for comprehensive logging
- Implements graceful shutdown with timeout and force kill fallback

### Log Streaming
- Real-time log display using threading and queue-based communication
- Thread-safe GUI updates using `root.after()`
- Timestamped log entries with different levels (INFO, SERVER, ERROR, WARNING)

### Interrupt Handling
- **Windows**: Sends `CTRL_C_EVENT` to process group
- **Unix/Linux**: Sends `SIGINT` to process group
- Implements 10-second graceful shutdown timeout before force termination

## Troubleshooting

### Common Issues

1. **"conda command not found"**:
   - Ensure conda is installed and available in your system PATH
   - Try running `conda --version` in your terminal first

2. **"open-webui command not found"**:
   - Make sure Open WebUI is installed in the specified conda environment
   - Verify by activating the environment manually and running `open-webui --help`

3. **Process won't stop**:
   - The application will try graceful shutdown first, then force kill after 10 seconds
   - Check the logs for any error messages

4. **No logs appearing**:
   - Ensure the conda environment exists and Open WebUI is properly installed
   - Check that you have the correct environment name

### Manual Testing

Before using the GUI, test your setup manually:

```bash
# Test conda activation
conda activate open-webui

# Test Open WebUI command
open-webui serve
```

## File Structure

```
webui_manager/
├── webui_manager.py    # Main application file
├── requirements.txt    # Dependencies (standard library only)
└── README.md          # This file
```

## Technical Details

- **GUI Framework**: tkinter (Python standard library)
- **Process Management**: subprocess with proper signal handling
- **Threading**: Separate threads for process execution and log processing
- **Cross-platform**: Handles Windows and Unix-like systems differently for process control
- **Memory Efficient**: Uses queue-based communication between threads