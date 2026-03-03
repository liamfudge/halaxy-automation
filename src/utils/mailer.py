import subprocess
import shlex

def draft_email_with_apple_mail(recipient: str, body: str):
    """
    Uses osascript (AppleScript runner) to open the native macOS Apple Mail app,
    create a new message window, set the recipient, subject, and body.
    
    The script prepares the draft and leaves it open for the user (Emma) to 
    review and manually click send.
    """
    
    # We must properly escape the body string for AppleScript
    # Replacing newlines with AppleScript returns, and wrapping in quotes carefully.
    escaped_body = body.replace('"', '\\"').replace('\n', '" & return & "')
    
    subject = "Halaxy Session Notes"
    
    script = f'''
    tell application "Mail"
        activate
        set theMessage to make new outgoing message with properties {{subject:"{subject}", content:"{escaped_body}", visible:true}}
        tell theMessage
            make new to recipient at end of to recipients with properties {{address:"{recipient}"}}
        end tell
    end tell
    '''
    
    try:
        # Run the applescript synchronously
        print(f"[Mailer] Opening Apple Mail to draft email to {recipient}...")
        process = subprocess.run(
            ['osascript', '-e', script], 
            capture_output=True, 
            text=True, 
            check=True
        )
        return True, "Email draft created successfully."
    except subprocess.CalledProcessError as e:
        error_msg = f"[Mailer Error] Failed to create email draft: {e.stderr}"
        print(error_msg)
        return False, error_msg

# Example Testing Use Case (can run file directly)
if __name__ == "__main__":
    test_body = "Hi parent,\n\nHere are the notes from today's session.\n\nBest,\nEmma"
    draft_email_with_apple_mail("test@example.com", test_body)
