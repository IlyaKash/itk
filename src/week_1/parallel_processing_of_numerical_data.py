from datetime import datetime
import json
import random
import multiprocessing
from concurrent.futures import ThreadPoolExecutor
import time

def generate_data(n: int)-> list[int]:
    random_numbers=[random.randint(1, 1000) for _ in range(n)]
    return random_numbers

def process_number(number: int)-> int:
    '''Вычисляем факториал числа'''
    t=1
    for i in range(2, number+1):
        t*=i
    return t



def var_A(data: list[int])-> list:
    

    result=[]
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures=[executor.submit(process_number, num) for num in data]
        result= [ (data[i], future.result()) for i, future in enumerate(futures) ]   
    return result

def var_B(data: list[int])-> list:
    with multiprocessing.Pool(processes=multiprocessing.cpu_count()) as pool:
        result=list(zip(data, pool.map(process_number, data)))
    return result
    
def worker(input_queue, result_queue):
    while True:
        task=input_queue.get()
        if task is None:
            return
        index, number=task
        result=process_number(number)
        result_queue.put((index, number, result))

def var_C(data: list[int])-> list:
    input_queue = multiprocessing.Queue()
    result_queue = multiprocessing.Queue()
    num_processes = min(multiprocessing.cpu_count(), len(data))
    tasks = [(i, number) for i, number in enumerate(data)]
    processes = []
    for _ in range(num_processes):
        p = multiprocessing.Process(target=worker, args=(input_queue, result_queue))
        p.start()
        processes.append(p)
    
    for task in tasks:
        input_queue.put(task)
    
    for _ in range(num_processes):
        input_queue.put(None)

    results = [None] * len(data)
    for _ in range(len(data)):
        index, number, result = result_queue.get()
        results[index] = (number, result)

    for p in processes:
        p.join()
    
    return results

def var_D(data: list[int])->list:
    result=[]
    for i in data:
        result.append((i, process_number(i)))
    return result

def save_results_to_file(results_data, filename_prefix="results"):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_filename = f"{filename_prefix}_{timestamp}.json"
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(results_data, f, indent=2, ensure_ascii=False)
    print(f"Результаты сохранены в JSON: {json_filename}")
    
def main():
    data=generate_data(50000)
    #data=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    print(f"Сгенерировано {len(data)} чисел для обработки")
    print(f"Количество CPU: {multiprocessing.cpu_count()}")
    start_time=time.time()
    result_a = var_A(data)
    time_a=time.time()-start_time

    start_time=time.time()
    result_b = var_B(data) 
    time_b=time.time()-start_time

    start_time=time.time()
    result_c = var_C(data)
    time_c=time.time()-start_time

    start_time=time.time()
    result_d = var_D(data)
    time_d=time.time()-start_time
    results_data = {
        'system_info': {
            'cpu_count': multiprocessing.cpu_count(),
            'data_size': len(data),
            'timestamp': datetime.now().isoformat()
        },
        'methods': {
            'ThreadPoolExecutor': {
                'time': time_a,
                'elements_count': len(result_a),
                'sample_results': result_a[:10]
            },
            'multiprocessing_Pool': {
                'time': time_b,
                'elements_count': len(result_b),
                'matches_A': result_a == result_b,
                'sample_results': result_b[:10]
            },
            'Process_Queue': {
                'time': time_c,
                'elements_count': len(result_c),
                'matches_A': result_a == result_c,
                'sample_results': result_c[:10]
            },
            'Sequential': {
                'time': time_d,
                'elements_count': len(result_d),
                'matches_A': result_a == result_d,
                'sample_results': result_d[:10]
            }
        }
    }
    

    print("Сравнение производительности:")
    print(f"Вариант А (ThreadPoolExecutor): {time_a:.4f} секунд")
    print(f"Вариант Б (multiprocessing.Pool): {time_b:.4f} секунд")
    print(f"Вариант В (Process + Queue): {time_c:.4f} секунд")
    print(f"Вариант D: {time_d:.4f} секунд")
    print()

    print(f"Результаты А и Б совпадают: {result_a == result_b}")
    print(f"Результаты А и В совпадают: {result_a == result_c}")
    print(f"Результаты А и D совпадают: {result_a == result_d}")


    save_results_to_file(results_data, "parallel_processing_results")
if __name__ == "__main__":
    main()