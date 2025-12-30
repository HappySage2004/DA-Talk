import time
from functools import wraps

def time_response(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Record the start time
        start_time = time.perf_counter()
        
        # Execute the original function
        result = func(*args, **kwargs)
        
        # Calculate elapsed time
        end_time = time.perf_counter()
        duration = end_time - start_time
        
        print(f"INFO -- Response generated in {duration:.2f} s ---")
        return result
    return wrapper