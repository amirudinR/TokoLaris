import streamlit.web.cli as stcli
import sys
import os

if __name__ == "__main__":
    # Set working directory
    if getattr(sys, 'frozen', False):
        # Running as bundled exe
        os.chdir(os.path.dirname(sys.executable))
    
    # Launch streamlit
    sys.argv = ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=127.0.0.1"]
    sys.exit(stcli.main())