
import time
import json
import psutil

from datetime import datetime


class ProcessMonitor:

    def get_processes(self):

        processes = []

        tracked_processes = []

        skipped = 0


        logical_cores = max(

            1,

            psutil.cpu_count(logical=True) or 1

        )


        # INITIAL CPU SAMPLING

        for process in psutil.process_iter(

            ["pid", "name"]

        ):

            try:

                process.cpu_percent(interval=None)

                tracked_processes.append(process)


            except (

                psutil.NoSuchProcess,

                psutil.AccessDenied,

                psutil.ZombieProcess

            ):

                skipped += 1


        # ALLOW CPU USAGE TO BE MEASURED

        time.sleep(1)


        # COLLECT PROCESS INFORMATION

        for process in tracked_processes:

            try:

                if not process.is_running():

                    skipped += 1

                    continue


                name = (

                    process.info.get("name")

                    or "Unavailable"

                )


                pid = process.pid


                # NORMALIZED CPU USAGE

                try:

                    raw_cpu = process.cpu_percent(

                        interval=None

                    )


                    cpu_usage = round(

                        raw_cpu / logical_cores,

                        2

                    )

                except (

                    psutil.AccessDenied,

                    psutil.NoSuchProcess

                ):

                    cpu_usage = None


                # MEMORY WORKING SET

                try:

                    memory_mb = round(

                        process.memory_info().rss

                        / (1024 ** 2),

                        2

                    )

                except (

                    psutil.AccessDenied,

                    psutil.NoSuchProcess

                ):

                    memory_mb = None


                # PROCESS STATUS

                try:

                    status = process.status()

                except (

                    psutil.AccessDenied,

                    psutil.NoSuchProcess

                ):

                    status = "Unavailable"


                processes.append({

                    "pid": pid,

                    "name": name,

                    "cpu_usage": cpu_usage,

                    "memory_mb": memory_mb,

                    "status": status

                })


            except (

                psutil.NoSuchProcess,

                psutil.AccessDenied,

                psutil.ZombieProcess

            ):

                skipped += 1


        # SORT BY CPU UTILIZATION

        processes.sort(

            key=lambda item:

                item["cpu_usage"]

                if item["cpu_usage"] is not None

                else -1,

            reverse=True

        )


        # TOP CPU CONSUMERS

        top_cpu = [
    item for item in processes
    if item["cpu_usage"] is not None
    and item["pid"] != 0
][:10]

        # TOP MEMORY CONSUMERS

        top_memory = sorted(

            [

                item for item in processes

                if item["memory_mb"] is not None

            ],

            key=lambda item: item["memory_mb"],

            reverse=True

        )[:10]


        return {

            "timestamp": datetime.now().isoformat(),

            "total_processes": len(psutil.pids()),

            "sampled_processes": len(processes),

            "skipped_processes": skipped,

            "logical_cpu_cores": logical_cores,

            "top_cpu_processes": top_cpu,

            "top_memory_processes": top_memory,

            "processes": processes,

            "recommendation": (

                "Review resource-intensive applications. "

                "High CPU or memory usage may be normal "

                "during demanding workloads. Save your "

                "work before closing any application."

            )

        }


# TERMINAL TESTING

if __name__ == "__main__":

    monitor = ProcessMonitor()


    print("=" * 65)

    print("FIXMATE AI - INTELLIGENT PROCESS MANAGER")

    print("=" * 65)


    try:

        result = monitor.get_processes()


        print(

            f"Total processes: "

            f"{result['total_processes']}"

        )


        print(

            f"Sampled processes: "

            f"{result['sampled_processes']}"

        )


        print("\nTOP CPU CONSUMERS\n")


        for item in result["top_cpu_processes"]:

            print(

                f"{item['name']:<30} "

                f"PID: {item['pid']:<8} "

                f"CPU: {item['cpu_usage']}%"

            )


        print("\nTOP MEMORY CONSUMERS\n")


        for item in result["top_memory_processes"]:

            print(

                f"{item['name']:<30} "

                f"PID: {item['pid']:<8} "

                f"RAM: {item['memory_mb']} MiB"

            )


        print("\nProcess scan completed.")

        print("No processes were modified or terminated.")


    except Exception as error:

        print(f"Process monitoring failed: {error}")
