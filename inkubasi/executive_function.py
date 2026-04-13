import sys
from io import StringIO

class UmbraExecutive:
    def execute_logic(self, code):
        old_stdout = sys.stdout
        redirected_output = sys.stdout = StringIO()
        old_stderr = sys.stderr
        redirected_error = sys.stderr = StringIO()
        
        try:
            exec(code)
        except Exception as e:
            print(f"ERROR: {e}")
        
        sys.stdout = old_stdout
        sys.stderr = old_stderr
        return redirected_output.getvalue(), redirected_error.getvalue()