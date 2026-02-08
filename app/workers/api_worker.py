import requests
from PySide6.QtCore import QThread, Signal
from app.utils.logger import LogManager

class ApiWorker(QThread):
    result_signal = Signal(bool, object)
    
    def __init__(self, task_type, api_url, api_key):
        super().__init__()
        self.task_type = task_type
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        self.log = LogManager.get_instance()

    def run(self):
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            
            self.log.info(f"API Worker: {self.task_type} - {self.api_url}")
            
            response = requests.get(
                f"{self.api_url}/models", 
                headers=headers, 
                timeout=10, 
                verify=False
            )
            
            if response.status_code == 200:
                if self.task_type == "fetch_models":
                    models = [m['id'] for m in response.json().get('data', [])]
                    self.log.info(f"Fetched {len(models)} models")
                    self.result_signal.emit(True, models)
                else:  # test connection
                    self.log.info("Connection test successful")
                    self.result_signal.emit(True, "✅ Connection successful!")
            else:
                error_msg = f"Error {response.status_code}"
                self.log.error(f"API test failed: {error_msg}")
                self.result_signal.emit(False, error_msg)
        except Exception as e:
            error_msg = f"Connection Error: {str(e)}"
            self.log.error(f"API Worker error: {error_msg}")
            self.log.exception("API Worker exception")
            self.result_signal.emit(False, error_msg)
