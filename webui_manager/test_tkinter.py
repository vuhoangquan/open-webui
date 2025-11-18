#!/usr/bin/env python3
"""
Simple test to check if tkinter is working
"""

import tkinter as tk
from tkinter import ttk, messagebox

def test_button_click():
    messagebox.showinfo("Test", "Tkinter is working!")

def main():
    print("Starting tkinter test...")
    
    # Create main window
    root = tk.Tk()
    root.title("Tkinter Test")
    root.geometry("300x200")
    
    # Add a label
    label = ttk.Label(root, text="Tkinter Test Application")
    label.pack(pady=20)
    
    # Add a button
    button = ttk.Button(root, text="Test Button", command=test_button_click)
    button.pack(pady=10)
    
    # Add close button
    close_button = ttk.Button(root, text="Close", command=root.destroy)
    close_button.pack(pady=10)
    
    print("Starting GUI mainloop...")
    root.mainloop()
    print("GUI closed.")

if __name__ == "__main__":
    main()