from collections import defaultdict
import asyncio

# Shared state
processing_results = defaultdict(list)  # {task_id: [result1, result2, ...]}
processing_complete = defaultdict(bool)  # {task_id: True/False}
processing_locks = defaultdict(asyncio.Lock)  # {task_id: asyncio.Lock()}

