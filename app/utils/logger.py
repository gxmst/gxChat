import logging
import os
from datetime import datetime
from PySide6.QtCore import Signal, QObject

class LogSignalHandler(logging.Handler, QObject):
    log_signal = Signal(str)
    
    def __init__(self):
        super().__init__()
        QObject.__init__(self)
    
    def emit(self, record):
        self.log_signal.emit(self.format(record))

class LogManager:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if not cls._instance:
            cls._instance = cls()
        return cls._instance
    
    def __init__(self):
        self.logger = logging.getLogger("ChatBox")
        self.logger.setLevel(logging.DEBUG)
        
        # 格式化器
        formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] %(message)s', datefmt='%H:%M:%S')
        
        # 文件处理器
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        log_file = os.path.join(log_dir, f"chatbox_{datetime.now().strftime('%Y-%m-%d')}.log")
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(formatter)
        self.logger.addHandler(fh)
        
        # 信号处理器（用于UI显示）
        self.signal_handler = LogSignalHandler()
        self.signal_handler.setFormatter(formatter)
        self.logger.addHandler(self.signal_handler)
    
    @staticmethod
    def log(msg):
        LogManager.get_instance().logger.info(msg)
    
    def info(self, msg):
        self.logger.info(msg)
    
    def debug(self, msg):
        self.logger.debug(msg)
    
    def warning(self, msg):
        self.logger.warning(msg)
    
    def error(self, msg):
        self.logger.error(msg)
    
    def exception(self, msg):
        self.logger.exception(msg)
