import psutil
import time
from datetime import timedelta
import json



try:
    import pynvml
except ImportError:
    pynvml = None




def get_cpu():
    return psutil.cpu_percent(interval=1)

def bytes_to_gb(value):
    return round(value / (1024 ** 3), 2)

def get_ram():
    memory = psutil.virtual_memory()
    return {
        'total': bytes_to_gb(memory.total),
        'available': bytes_to_gb(memory.available),
        'percent': memory.percent,
        'used': bytes_to_gb(memory.used),
        'free': bytes_to_gb(memory.free)
    }
    
def get_storage():
    drives = {}

    for drive in psutil.disk_partitions():
        if 'remote' in drive.opts:
            continue

        try:
            storage = psutil.disk_usage(drive.mountpoint)

            drives[drive.mountpoint] = {
                'filesystem': drive.fstype,
                'total': bytes_to_gb(storage.total),
                'used': bytes_to_gb(storage.used),
                'free': bytes_to_gb(storage.free),
                'percent': storage.percent
            }

        except OSError:
            continue

    return drives

def get_uptime():
    uptime_seconds = time.time() - psutil.boot_time()
    return str(timedelta(seconds=int(uptime_seconds)))

def get_system_info():
    return {
        'cpu': get_cpu(),
        'ram': get_ram(),
        'storage': get_storage(),
        'uptime': get_uptime(),
        'gpu': get_gpu()
    }
    

def get_gpu():
    if pynvml is None:
        return None
    try:
        pynvml.nvmlInit()

        try:
            gpu = pynvml.nvmlDeviceGetHandleByIndex(0)
            memory = pynvml.nvmlDeviceGetMemoryInfo(gpu)

            return {
                'name': pynvml.nvmlDeviceGetName(gpu),
                'temperature': pynvml.nvmlDeviceGetTemperature(
                    gpu, pynvml.NVML_TEMPERATURE_GPU
                ),
                'utilization': pynvml.nvmlDeviceGetUtilizationRates(gpu).gpu,
                'vram_total': bytes_to_gb(memory.total),
                'vram_used': bytes_to_gb(memory.used),
                'vram_free': bytes_to_gb(memory.free)
            }

        finally:
            pynvml.nvmlShutdown()

    except pynvml.NVMLError:
        return None

if __name__ == "__main__":
    print(json.dumps(get_system_info(), indent=4))





