TapTooPrinter - 2DPrinter on FlockMod
A fast, lightweight Python auto-draw bot designed to convert images or generated text into black-and-white line sketches and "print" them automatically onto any digital canvas (like in-game drawing boards, MS Paint, etc.) by simulating precise mouse movements.

🛠️ Complete Setup Guide (From Scratch)
Follow these steps to set up Python, install the dependencies, and run the application.

Step 1: Install Python
If Python is not installed on the computer yet, follow these instructions:

Go to the official website: python.org/downloads

Download the latest version for the operating system (Windows, macOS, or Linux).

Crucial Step for Windows: Run the installer and make sure to check the box that says "Add python.exe to PATH" at the bottom of the window before clicking Install Now.

Complete the installation wizard.

To verify that Python was installed correctly, open the terminal or command prompt and run:

python --version

Step 2: Install Dependencies
TapTooPrinter requires a few external libraries to manage images (pillow), simulate clicks (pyautogui), and handle background keyboard shortcuts (pynput).

Open the terminal (Terminal on macOS/Linux, or cmd / PowerShell on Windows) and run the following command:

pip install pillow pyautogui pynput

Note for macOS/Linux users: If the system does not recognize pip, try using pip3 install pillow pyautogui pynput instead.

Step 3: Save and Run the Script
Copy the full Python source code of the application.

Create a new text file on the computer, paste the code inside, and save it as main.py (ensure the extension is .py and not .txt).

In the terminal, navigate to the folder where the file was saved using the cd command (e.g., cd Desktop).

Launch the application by executing:


python TapTooPrint.py

🚀 How to Use1.Load Content:Step 1.Open the application. Use Option A to load an image file, or use Option B to type a word and click "Generate Text".2.Adjust Settings:Step 2.Fine-tune the Line Detail, Resolution, Scale, and Drawing Speed using the sliders. Check the Sketch Preview box to see how the lines will look.3.Position the Mouse:Step 3.Switch over to the target drawing game or application (e.g., MS Paint). Hover the mouse cursor exactly where the top-left corner of the drawing should begin.4.Start Printing:Step 4.Press the global hotkey CTRL + ALT + S to trigger the bot. A 2-second countdown will show in the status bar before drawing begins. Do not move the mouse manually during this process.🛑 Emergency Stop FeaturesIf the bot starts misbehaving or needs to be stopped immediately, two safety mechanisms are available:Keyboard Shortcut: Press CTRL + ALT + Q at any moment to kill the drawing process instantly.Mouse Fail-Safe: Slam the mouse cursor violently into the absolute top-left corner of the screen (coordinate 0,0). This triggers a hardware fail-safe that terminates execution immediately.📝 CreditsDeveloper: made by NEXE
