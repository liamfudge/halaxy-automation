import webview
import threading
import sys
import os

from backend.api import Api

def get_entrypoint():
    """
    Returns the absolute path to the frontend index.html
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, 'frontend', 'index.html')

def main():
    # Instantiate the backend API to expose to the JS frontend
    api = Api()

    # Create the webview window
    # We set it to a reasonable size and configure it to use the api instance
    window = webview.create_window(
        'Halaxy Automation Controller',
        url=get_entrypoint(),
        js_api=api,
        width=960,
        height=720,
        resizable=True,
        text_select=False
    )
    
    # Store reference to window in api so it can send events/updates if needed
    api.set_window(window)

    # Start the webview
    # debug=False disables the right-click inspect element for a cleaner production feel
    webview.start(debug=False)

if __name__ == '__main__':
    main()
