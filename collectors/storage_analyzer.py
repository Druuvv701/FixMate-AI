
import os
import stat
import time
import heapq
import json

from pathlib import Path

from collectors.system_monitor import SystemMonitor


class StorageAnalyzer:

    MAX_ENTRIES = 100000

    MAX_SCAN_SECONDS = 20

    TOP_FILES = 20


    CATEGORIES = {

        "Videos": {

            ".mp4", ".mkv", ".avi", ".mov",
            ".webm", ".wmv", ".m4v"

        },

        "Images": {

            ".jpg", ".jpeg", ".png", ".webp",
            ".gif", ".bmp", ".heic", ".raw"

        },

        "Audio": {

            ".mp3", ".wav", ".flac",
            ".aac", ".m4a", ".ogg"

        },

        "Documents": {

            ".pdf", ".doc", ".docx",
            ".txt", ".ppt", ".pptx",
            ".xls", ".xlsx", ".csv"

        },

        "Archives": {

            ".zip", ".rar", ".7z",
            ".tar", ".gz"

        },

        "Installers": {

            ".exe", ".msi", ".msix"

        },

        "Development files": {

            ".py", ".js", ".ts", ".tsx",
            ".html", ".css", ".json",
            ".ipynb", ".java", ".c", ".cpp"

        },

        "Editing projects": {

            ".prproj", ".aep", ".psd",
            ".ai", ".blend", ".drp"

        }

    }


    def __init__(self):

        self.monitor = SystemMonitor()

        self.home = Path.home()

        self.folder_names = [

            "Desktop",

            "Downloads",

            "Documents",

            "Pictures",

            "Videos",

            "Music"

        ]


    # FILE CATEGORY CLASSIFICATION

    def get_category(self, filename):

        extension = Path(filename).suffix.lower()


        for category, extensions in self.CATEGORIES.items():

            if extension in extensions:

                return category


        return "Other files"


    # SKIP LINKS AND WINDOWS REPARSE POINTS

    def is_reparse_point(self, file_stat):

        attributes = getattr(

            file_stat,

            "st_file_attributes",

            0

        )


        reparse_flag = getattr(

            stat,

            "FILE_ATTRIBUTE_REPARSE_POINT",

            0x400

        )


        return (

            stat.S_ISLNK(file_stat.st_mode)

            or bool(attributes & reparse_flag)

        )


    # MAIN STORAGE SCAN

    def analyze(self):

        start_time = time.monotonic()


        category_sizes = {}

        folder_sizes = {}

        largest_files = []

        files_scanned = 0

        entries_scanned = 0

        skipped_entries = 0

        scanned_folders = []

        unavailable_folders = []

        scan_complete = True

        stop_reason = None


        # SCAN PERSONAL FOLDERS ONLY

        for folder_name in self.folder_names:

            root = self.home / folder_name


            try:

                root_stat = root.lstat()


                if (

                    not stat.S_ISDIR(root_stat.st_mode)

                    or self.is_reparse_point(root_stat)

                ):

                    unavailable_folders.append(folder_name)

                    continue


            except OSError:

                unavailable_folders.append(folder_name)

                continue


            scanned_folders.append(folder_name)

            folder_sizes[folder_name] = 0


            pending = [root]


            while pending:

                current_directory = pending.pop()


                try:

                    with os.scandir(current_directory) as entries:

                        for entry in entries:


                            # LIMIT SCAN DURATION

                            if (

                                time.monotonic() - start_time

                                >= self.MAX_SCAN_SECONDS

                            ):

                                scan_complete = False

                                stop_reason = "Time limit reached"

                                break


                            # LIMIT SCAN SIZE

                            if entries_scanned >= self.MAX_ENTRIES:

                                scan_complete = False

                                stop_reason = "Entry limit reached"

                                break


                            entries_scanned += 1


                            try:

                                info = entry.stat(

                                    follow_symlinks=False

                                )


                                if self.is_reparse_point(info):

                                    skipped_entries += 1

                                    continue


                                if stat.S_ISDIR(info.st_mode):

                                    pending.append(

                                        Path(entry.path)

                                    )

                                    continue


                                if not stat.S_ISREG(info.st_mode):

                                    continue


                                size = info.st_size

                                files_scanned += 1


                                category = self.get_category(

                                    entry.name

                                )


                                category_sizes[category] = (

                                    category_sizes.get(category, 0)

                                    + size

                                )


                                folder_sizes[folder_name] += size


                                relative_path = str(

                                    Path(entry.path).relative_to(

                                        self.home

                                    )

                                )


                                file_record = (

                                    size,

                                    relative_path

                                )


                                if len(largest_files) < self.TOP_FILES:

                                    heapq.heappush(

                                        largest_files,

                                        file_record

                                    )


                                elif file_record > largest_files[0]:

                                    heapq.heapreplace(

                                        largest_files,

                                        file_record

                                    )


                            except OSError:

                                skipped_entries += 1


                except OSError:

                    skipped_entries += 1


                if not scan_complete:

                    break


            if not scan_complete:

                break


        # FORMAT FILE CATEGORIES

        categories = [

            {

                "category": name,

                "size_bytes": size,

                "size_gb": round(

                    size / (1024 ** 3),

                    3

                )

            }

            for name, size in sorted(

                category_sizes.items(),

                key=lambda item: item[1],

                reverse=True

            )

        ]


        # FORMAT FOLDER SIZES

        folders = [

            {

                "folder": name,

                "size_bytes": size,

                "size_gb": round(

                    size / (1024 ** 3),

                    3

                )

            }

            for name, size in sorted(

                folder_sizes.items(),

                key=lambda item: item[1],

                reverse=True

            )

        ]


        # FORMAT LARGEST FILES

        top_files = [

            {

                "name": Path(path).name,

                "relative_path": path,

                "category": self.get_category(path),

                "size_bytes": size,

                "size_mb": round(

                    size / (1024 ** 2),

                    2

                )

            }

            for size, path in sorted(

                largest_files,

                reverse=True

            )

        ]


        # ACTUAL SYSTEM DRIVE INFORMATION

        disk = self.monitor.get_disk_info()


        total_scanned = sum(category_sizes.values())


        elapsed = time.monotonic() - start_time


        # FINAL ANALYSIS RESULT

        return {

            "disk": disk,

            "files_scanned": files_scanned,

            "entries_scanned": entries_scanned,

            "skipped_entries": skipped_entries,

            "scan_complete": scan_complete,

            "stop_reason": stop_reason,

            "scan_duration_seconds": round(elapsed, 2),

            "total_scanned_gb": round(

                total_scanned / (1024 ** 3),

                3

            ),

            "categories": categories,

            "folders": folders,

            "largest_files": top_files,

            "scanned_folders": scanned_folders,

            "unavailable_folders": unavailable_folders,

            "recommendation": (

                "Review large files and unused installers. "

                "Back up important files before removing "

                "or transferring them. No files were deleted."

            )

        }


# TERMINAL TESTING

if __name__ == "__main__":

    analyzer = StorageAnalyzer()


    print("=" * 60)

    print("FIXMATE AI - INTELLIGENT STORAGE ANALYZER")

    print("=" * 60)

    print("\nScanning personal folders...\n")


    try:

        result = analyzer.analyze()


        print(json.dumps(result, indent=4))


        print("\nStorage analysis completed.")

        print("No files were modified or deleted.")


    except Exception as error:

        print(f"Storage analysis failed: {error}")
