import asyncio

execution_queue = asyncio.Queue()


async def enqueue_execution(execution_id: int):
    await execution_queue.put(execution_id)


async def dequeue_execution():
    return await execution_queue.get()


def complete_execution():
    execution_queue.task_done()
