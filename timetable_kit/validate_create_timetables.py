#!/usr/bin/env python3

"""
TODO:
For the .list trains, suggest running all the index numbers first with the -r -a 
so the spec files are updated individually, getting the correct date.  Then go back
and run one index for that .list train with the -r -a -g flags (test this).
"""

"""
validate_create_timetables.py

This script will help you easily find spec files that need the train
numbers updated. This happens *A LOT* for Acela and NEC trains but, 
also it happens for Keystone and Empire Service. 

Even if some routes do not have their train numbers changing, this script
will update the corresponding .toml file for the latest working 
reference date.

When you run the commands below, you will get a printout of the valid train
numbers, often with the day of the week, that you can put into the appropriate
.csv file using a text editor.  You can then open the .csv file using a 
spreadsheet editor like Open Office "ocalc" to modify columns and rows as 
needed. 

Prerequisites:
    pip install beautifulsoup4 (used for checking HTML output)

For example, here is sample output showing the train numbers that should
appear in a spec file:


=== [3] Acela - Saturday Northbound ===
Reference date: 20261003 (Saturday)
Day filter: saturday
CSV: /home/juckins/ttkit/timetable_kit/timetable_kit/specs_amtrak/acela-saturday-nb.csv
TOML up to date: acela-saturday-nb.toml (reference_date = "20261003")
Full list_trains command: ./list_trains.py --acela --reference-date 20261003 --day saturday --sort NYP WAS NYP NYP BOS
Trains from ./list_trains.py --acela: ['2250', '2252', '2254', '2208', '2256', '2258', '2260', '2262', '2224', '2226']
Trains from CSV first line: ['2250', '2252', '2254', '2208', '2256', '2258', '2260', '2262', '2224', '2226']
Trains for CSV cut & paste: [2250 saturday,2252 saturday,2254 saturday,2208 saturday,2256 saturday,2258 saturday,2260 saturday,2262 saturday,2224 saturday,2226 saturday]
MATCH: Train numbers are identical.


Using the command-line argument (-r / --run-create), this script will also 
create timetables after checking the spec files for validation of train numbers 
and dates.  The output directory, author, and other settings can be configured 
globally or overridden via CLI flags. By default, timetable creation uses individual 
CSV files. Use the -g / --group flag to generate timetables using group spec 
(.list) files after validating all member CSVs in that group.

Usage Examples:
    # Print detailed help and running instructions (also default when run with no args):
    ./validate_create_timetables.py
    ./validate_create_timetables.py -h

    # List all available spec file checks:
    ./validate_create_timetables.py -l

    # Run all spec file checks for a date 2 weeks out (the default):
    ./validate_create_timetables.py -A

    # Run all spec file checks, but after the script runs, show only the MISMATCH
    # entries in the summary report.  This means you need to edit the appropriate spec file:
    ./validate_create_timetables.py -A -m

    # Run and check specific spec files (or groups of spec files) and in the final output 
    # print a list of the passing/valid .csv/.toml files:
    ./validate_create_timetables.py -c Acela -p
    ./validate_create_timetables.py -c 0 1 2 -p
    ./validate_create_timetables.py -c 0-5 -p

    # Like the command above, but then generate the individual timetables for spec files 
    # that pass their checks (the default behavior with -r):
    ./validate_create_timetables.py -c Acela -r
    ./validate_create_timetables.py -c 0 1 5 -r

    # Generate timetables using group spec (.list) files (-g), ensuring all individual 
    # CSVs in the group pass validation first:
    ./validate_create_timetables.py -c Acela -r -g

    # Run and check specific check files, generate individual timetables, but also use the "-a" flag
    # to try and get around the "No trip found" errors using "auto-recovery":
    ./validate_create_timetables.py -c Crescent -r -a
    ./validate_create_timetables.py -c 15 16 -r -a

    # Like the command above, but use the "-w 3" flag to look for dates 3 weeks out.
    # This is for the Empire Service:
    ./validate_create_timetables.py -c 17 18 19 20 -r -a -w 3

    # Run timetable generation using custom output directory or author credit:
    ./validate_create_timetables.py -c 0 1 2 -r --output-dir ./out --author "Your Name <url>"

Finally, a warning will be printed if the GTFS data is too old and needs to be re-downloaded.
I did not make this download automatically because sometimes you want to run the program using
slightly older GTFS data to check for problems that Amtrak unfortunately introduces. 


Change Log:
2026-08-20  AI/C.Juckins  Script started.
2026-08-23  AI/C.Juckins  Appended ref_weekday to train numbers in CSV cut & paste output.
2026-08-23  AI/C.Juckins  Updated output order and labeling for train printouts.
2026-08-23  AI/C.Juckins  Preserved train output sequence from list_trains.py (removed numerical sorting)
                          and added explicit CSV cut & paste output line without single quotes.
2026-08-21  AI/C.Juckins  Added green banner output when GTFS data is current and valid.
2026-08-21  AI/C.Juckins  Added prominent red warning if GTFS file is older than 36 hours (or missing).
2026-08-21  AI/C.Juckins  Added explicit status tracking in summary for auto-recovered timetables.
2026-08-21  AI/C.Juckins  Updated auto-recovery to rewrite .toml reference dates upon successful recovery.
2026-08-21  AI/C.Juckins  Made auto-recovery optional via -a / --auto-recover flag.
2026-08-21  AI/C.Juckins  Added auto-recovery logic for "No trip found" errors using --search 14.
2026-08-21  AI/C.Juckins  Added exit code tracking for timetable creation errors.
2026-08-21  AI/C.Juckins  Added auto-recovery to try additional dates if the "No trip found" 
                          error occurs on a certain day.
2026-09-04  AI/C.Juckins  Lake Shore Limited needs to ignore trains 50, 51.
                          Valley Flyer ignores train 125 as it's a special case. 
2026-09-16  AI/C.Juckins  Update documentation and Usage Examples.
2026-09-28  AI/C.Juckins  Update notes for some NEC LD trains. 
2026-10-03  AI/C.Juckins  Integrated BeautifulSoup HTML cell validation and consolidated summary report.
                          Used to find days frequency problems ("BOS" instead of Mo-Fr, SaSu, etc.)
                          Occurs when invalid station code is used for the train's route.
2026-10-04  AI/C.Juckins  Enhanced -c / --check argument to seamlessly support multiple space-separated
                          values, individual indices, ranges, and text queries.
2026-10-11  AI/C.Juckins  Enhancements for advanced timetable creation and troubleshooting:
                          Added a new argument --combine-pdfs that combines separate PDF files for .list 
                          spec files (requires -r and -a).  This can be used when a .list PDF fails
                          to be created because of 'No trip found' errors.
                          Similarly, the new argument --combine-htmls will combine separate HTML pages 
                          for .list spec files (also requires -r and -a) when a .list HTML fails 
                          to get created.  NOTE: --combine-htmls requires Ghostscript 'gs' on linux.
                          An example command to use with these "combine" options is the following:

                          ./validate_create_timetables.py -c 12-13 -w 3 -r -a --combine-pdfs --combine-htmls

                          -c 12-13: the 2 Carolinian spec files.
                              -w 3: looks for a valid date 3 weeks out.
                                -r: runs timetable creation to make the PDFs/HTML files.
                                -a: automatically searches for a valid reference date and retries timetable
                                    creation if 'No trip found' error occurs.

2026-10-13  AI/C.Juckins  Fix bug when checking valid days frequency problems.
2026-10-24  C.Juckins     Added a "split" Vermonter (weekdays and weekends separated). Only way to create
                          a document when GTFS data is wonky and you need to create the weekday with 1 
                          calendar date and the weekend with another calendar date. The manually-combined
                          PDF using ghostscript can be run on the command line using the generated output 
                          files, like this:
                          $ gs -dNOPAUSE -sDEVICE=pdfwrite -sOUTPUTFILE=vermonter.pdf \
                            -dBATCH vermonter-split-weekend.pdf vermonter-split-weekday.pdf
2026-11-03  AI/C.Juckins  Changed default timetable creation behavior to use individual CSV files
                          instead of group spec files. Added new -g / --group option to create
                          timetables using group files after validating all member CSVs. Removed legacy -f flag.
2026-11-08  AI/C.Juckins  Added green banner output when station data is less than 60 days old.  Make it red
                          if older.  This is done as a reminder to keep station services, etc fresh and 
                          current.
2026-11-25  AI/C.Juckins  Added red ANSI coloring for HTML validation warnings, mismatches,
                          and generation/combination errors (when output is a TTY).
2026-12-01  AI/C.Juckins  Print help by default when invoked with no arguments; added -A / --all flag
                          to run all configured spec checks explicitly.
"""

import argparse
import glob
import os
import subprocess
import sys
import re
import shlex
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Optional, Tuple
from bs4 import BeautifulSoup

# ---------------------------------------------------------------------------
# Configuration - adjust these if your paths differ
# ---------------------------------------------------------------------------

LIST_TRAINS_DIR = Path("/home/juckins/ttkit/timetable_kit/timetable_kit")
SPECS_DIR = LIST_TRAINS_DIR / "specs_amtrak"

TIMETABLE_SCRIPT = "./timetable.py"
DEFAULT_OUTPUT_DIR = Path("/home/juckins/ttkit/timetable_kit/timetable_kit/output")
DEFAULT_AUTHOR = 'Christopher Juckins <a href="https://juckins.net">https://juckins.net</a>'

GTFS_FILE_PATH = Path.home() / ".local/share/timetable_kit/amtrak/gtfs.zip"
GTFS_MAX_AGE_HOURS = 36

STATIONS_FILE_PATH = Path.home() / ".local/share/timetable_kit/amtrak/stations/data.stations.json"
STATIONS_MAX_AGE_DAYS = 60

WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}

# ANSI Escape Sequences for Colored Text
RED_BOLD = "\033[1;31m"
GREEN_BOLD = "\033[1;32m"
RESET = "\033[0m"


def color_red(text: str) -> str:
    if sys.stdout.isatty():
        return f"{RED_BOLD}{text}{RESET}"
    return text

# ---------------------------------------------------------------------------
# Checks to run. Add a new dict here for each new CSV / command combination.
# ---------------------------------------------------------------------------
CHECKS = [
    {
        "name": "Acela - Weekday Southbound",
        "script": "./list_trains.py --acela",
        "day": "weekday",
        "sort": ["NYP", "BOS", "NYP", "NYP", "WAS"],
        "csv": SPECS_DIR / "acela-weekday-sb.csv",
        "ref_weekday": "tuesday",
        "spec": "acela.list",
    },
    {
        "name": "Acela - Weekday Northbound",
        "script": "./list_trains.py --acela",
        "day": "weekday",
        "sort": ["NYP", "WAS", "NYP", "NYP", "BOS"],
        "csv": SPECS_DIR / "acela-weekday-nb.csv",
        "ref_weekday": "tuesday",
        "spec": "acela.list",
    },
    {
        "name": "Acela - Saturday Southbound",
        "script": "./list_trains.py --acela",
        "day": "saturday",
        "sort": ["NYP", "BOS", "NYP", "NYP", "WAS"],
        "csv": SPECS_DIR / "acela-saturday-sb.csv",
        "ref_weekday": "saturday",
        "spec": "acela.list",
    },
    {
        "name": "Acela - Saturday Northbound",
        "script": "./list_trains.py --acela",
        "day": "saturday",
        "sort": ["NYP", "WAS", "NYP", "NYP", "BOS"],
        "csv": SPECS_DIR / "acela-saturday-nb.csv",
        "ref_weekday": "saturday",
        "spec": "acela.list",
    },
    {
        "name": "Acela - Sunday Southbound",
        "script": "./list_trains.py --acela",
        "day": "sunday",
        "sort": ["NYP", "BOS", "NYP", "NYP", "WAS"],
        "csv": SPECS_DIR / "acela-sunday-sb.csv",
        "ref_weekday": "sunday",
        "spec": "acela.list",
    },
    {
        "name": "Acela - Sunday Northbound",
        "script": "./list_trains.py --acela",
        "day": "sunday",
        "sort": ["NYP", "WAS", "NYP", "NYP", "BOS"],
        "csv": SPECS_DIR / "acela-sunday-nb.csv",
        "ref_weekday": "sunday",
        "spec": "acela.list",
    },

    {
        "name": "Adirondack",
        "day": None,
        "sort": ["MTR", "MTR", "NYP", "NYP", "MTR"],
        "csv": SPECS_DIR / "adirondack.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Auto Train",
        "day": None,
        "sort": ["LOR", "LOR", "SFA", "SFA", "LOR"],
        "csv": SPECS_DIR / "auto-train.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Berkshire Flyer",
        "day": None,
        "sort": ["NYP", "NYP", "PIT", "PIT", "NYP", "ALB", "PIT", "PIT", "ALB"],
        "csv": SPECS_DIR / "berkshire-flyer.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Borealis",
        "day": None,
        "sort": ["CHI", "CHI", "MSP", "MSP", "CHI"],
        "csv": SPECS_DIR / "borealis.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "California Zephyr",
        # Include buses in spec file for timetable completeness.
        "day": None,
        "sort": ["CHI", "CHI", "EMY", "EMY", "CHI"],
        "csv": SPECS_DIR / "california-zephyr.csv",
        "ref_weekday": "tuesday",
        "allowed_csv_trains": ['5005', '5006'],
    },

    {
        "name": "Cardinal",
        "day": None,
        "sort": ["NYP", "NYP", "CHI", "CHI", "NYP"],
        "csv": SPECS_DIR / "cardinal.csv",
        "ref_weekday": "wednesday",
        "ignore_trains": ['48', '49'],
    },

    {
        "name": "Carolinian/Piedmont - Southbound",
        "day": None,
        "sort": ["RGH", "RGH", "CLT", "GRO", "CLT"],
        "csv": SPECS_DIR / "carolinian-piedmont-sb.csv",
        "ref_weekday": "tuesday",
        "spec": "carolinian-piedmont.list",
    },
    {
        "name": "Carolinian/Piedmont - Northbound",
        "day": None,
        "sort": ["CLT", "CLT", "GRO", "CLT", "RGH", "CLT", "NYP"],
        "csv": SPECS_DIR / "carolinian-piedmont-nb.csv",
        "ref_weekday": "tuesday",
        "spec": "carolinian-piedmont.list",
    },

    {
        "name": "Cascades - Northbound",
        "day": None,
        "sort": ["SEA", "SEA", "VAC", "PDX", "SEA", "EUG", "PDX"],
        "csv": SPECS_DIR / "cascades-nb.csv",
        "ref_weekday": "tuesday",
        "spec": "cascades.list",
        "allowed_csv_trains": ['5622', '5604'],
    },
    {
        "name": "Cascades - Southbound",
        "day": None,
        "sort": ["SEA", "VAC", "SEA", "SEA", "PDX", "PDX", "EUG"],
        "csv": SPECS_DIR / "cascades-sb.csv",
        "ref_weekday": "tuesday",
        "spec": "cascades.list",
        "allowed_csv_trains": ['5605', '5677'],
    },

    {
        "name": "City of New Orleans / Illini / Saluki",
        "day": None,
        "sort": ["CHI", "CHI", "CDL", "CDL", "CHI"],
        "csv": SPECS_DIR / "city-of-new-orleans-illini-saluki.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Coast Starlight",
        # Include buses in spec file for timetable completeness.
        "day": None,
        "sort": ["SEA", "SEA", "LAX", "LAX", "SEA"],
        "csv": SPECS_DIR / "coast-starlight.csv",
        "ref_weekday": "tuesday",
        "allowed_csv_trains": ['6610', '5011', '5014', '6619'],
    },

    {
        "name": "Crescent",
        "day": None,
        "sort": ["NYP", "NYP", "NOL", "NOL", "NYP", "NYP", "ATL", "ATL", "NYP"],
        "csv": SPECS_DIR / "crescent.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Empire Builder & Borealis",
        "day": None,
        "sort": ["CHI", "CHI", "PDX", "PDX", "CHI", "CHI", "SEA", "SEA", "CHI", "CHI", "MSP", "MSP", "CHI"],
        "csv": SPECS_DIR / "empire-builder-borealis.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Empire Service - Weekday Westbound",
        "day": "weekday",
        "sort": ["ALB", "NYP", "ALB", "ALB", "NFL"],
        "csv": SPECS_DIR / "empire-service-weekday-wb.csv",
        "ref_weekday": "wednesday",
        "spec": "empire-service.list",
    },
    {
        "name": "Empire Service - Weekday Eastbound",
        "day": "weekday",
        "sort": ["ALB", "ALB", "NYP", "NFL", "ALB"],
        "csv": SPECS_DIR / "empire-service-weekday-eb.csv",
        "ref_weekday": "wednesday",
        "spec": "empire-service.list",
    },
    {
        "name": "Empire Service - Weekend Westbound",
        "day": "weekend",
        "sort": ["ALB", "NYP", "ALB", "ALB", "NFL"],
        "csv": SPECS_DIR / "empire-service-weekend-wb.csv",
        "ref_weekday": "saturday",
        "spec": "empire-service.list",
    },
    {
        "name": "Empire Service - Weekend Eastbound",
        "day": "weekend",
        "sort": ["ALB", "ALB", "NYP", "NFL", "ALB"],
        "csv": SPECS_DIR / "empire-service-weekend-eb.csv",
        "ref_weekday": "saturday",
        "spec": "empire-service.list",
    },

    {
        "name": "Ethan Allen Express",
        "day": None,
        "sort": ["BTN", "BTN", "NYP", "NYP", "BTN"],
        "csv": SPECS_DIR / "ethan-allen-express.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Floridian",
        "day": None,
        "sort": ["CHI", "CHI", "MIA", "MIA", "CHI"],
        "csv": SPECS_DIR / "floridian.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Heartland Flyer",
        # Include multiple trains in spec file for timetable completeness.
        "day": None,
        "sort": ["OKC", "OKC", "FTW", "FTW", "OKC"],
        "csv": SPECS_DIR / "heartland-flyer.csv",
        "ref_weekday": "tuesday",
        "allowed_csv_trains": ['3', '4', '21', '22', '8903', '8904']
    },

    {
        "name": "Hiawatha - Southbound",
        "day": None,
        "sort": ["MKE", "MKE", "CHI"],
        "csv": SPECS_DIR / "hiawatha-sb.csv",
        "ref_weekday": "tuesday",
        "ignore_trains": ['8', '28'],
        "spec": "hiawatha.list",
    },
    {
        "name": "Hiawatha - Northbound",
        "day": None,
        "sort": ["CHI", "CHI", "MKE"],
        "csv": SPECS_DIR / "hiawatha-nb.csv",
        "ref_weekday": "tuesday",
        "ignore_trains": ['7', '27'],
        "spec": "hiawatha.list",
    },

    {
        "name": "Illinois-Missouri Services (Lincoln Service / Missouri River Runner)",
        "day": None,
        "sort": ["CHI", "CHI", "STL", "STL", "CHI", "STL", "KCY", "KCY", "STL", "CHI", "KCY", "KCY", "CHI"],
        "csv": SPECS_DIR / "lincoln-service-missouri-river-runner.csv",
        "ref_weekday": "tuesday",
        "spec": "illinois-missouri-services.list",
    },
    {
        "name": "Illinois-Missouri Services (Galesburg and Quincy)",
        "day": None,
        "sort": ["CHI", "CHI", "GBB", "GBB", "CHI", "CHI", "QCY", "QCY", "CHI"],
        "csv": SPECS_DIR / "quincy.csv",
        "ref_weekday": "tuesday",
        "spec": "illinois-missouri-services.list",
    },
    {
        "name": "Illinois-Missouri Services (City of New Orleans / Illini / Saluki)",
        "day": None,
        "sort": ["CHI", "CHI", "CDL", "CDL", "CHI"],
        "csv": SPECS_DIR / "city-of-new-orleans-illini-saluki.csv",
        "ref_weekday": "tuesday",
        "spec": "illinois-missouri-services.list",
    },

    {
        "name": "Keystone Service - Weekday Westbound",
        "day": "weekday",
        "sort": ["PHL", "PHL", "HAR"],
        "csv": SPECS_DIR / "keystone-service-weekday-wb.csv",
        "ref_weekday": "tuesday",
        "spec": "keystone-service.list",
    },
    {
        "name": "Keystone Service - Weekday Eastbound",
        "day": "weekday",
        "sort": ["PHL", "HAR", "PHL"],
        "csv": SPECS_DIR / "keystone-service-weekday-eb.csv",
        "ref_weekday": "tuesday",
        "spec": "keystone-service.list",
    },  
    {
        "name": "Keystone Service - Weekend Westbound",
        "day": "weekend",
        "sort": ["PHL", "PHL", "HAR"],
        "csv": SPECS_DIR / "keystone-service-weekend-wb.csv",
        "ref_weekday": "saturday",
        "spec": "keystone-service.list",
    },
    {
        "name": "Keystone Service - Weekend Eastbound",
        "day": "weekend",
        "sort": ["PHL", "HAR", "PHL"],
        "csv": SPECS_DIR / "keystone-service-weekend-eb.csv",
        "ref_weekday": "saturday",
        "spec": "keystone-service.list",
    },

    {
        "name": "Lake Shore Limited",
        "day": None,
        "sort": ["CHI", "CHI", "NYP", "NYP", "CHI", "CHI", "BOS", "BOS", "CHI"],
        "csv": SPECS_DIR / "lake-shore-limited.csv",
        "ref_weekday": "tuesday",
        "ignore_trains": ['50',  '51'],
    },

    {
        "name": "Maple Leaf",
        # Include 7097,7098 in spec file because these are VIA train numbers.
        "day": None,
        "sort": ["TWO", "TWO", "NFS", "NFS", "TWO", "NFL", "NYP", "NYP", "NFL"],
        "csv": SPECS_DIR / "maple-leaf.csv",
        "ref_weekday": "tuesday",
        "allowed_csv_trains": ['7097', '7098'],
        "ignore_trains": ['280', '281', '283', '284'],
    },

    {
        "name": "Mardi Gras",
        "day": None,
        "sort": ["MOE", "MOE", "NOL", "NOL", "MOE"],
        "csv": SPECS_DIR / "mardi-gras.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Michigan Services (Wolverine/Blue Water)",
        "day": None,
        "sort": ["CHI", "CHI", "BTL", "BTL", "CHI", "BTL", "PTH", "PTH", "BTL"],
        "csv": SPECS_DIR / "wolverine-blue-water.csv",
        "ref_weekday": "tuesday",
        "spec": "michigan-services.list",
    },
    {
        "name": "Michigan Services (Pere Marquette)",
        "day": None,
        "sort": ["CHI", "CHI", "GRR", "GRR", "CHI"],
        "csv": SPECS_DIR / "pere-marquette.csv",
        "ref_weekday": "tuesday",
        "spec": "michigan-services.list",
    },

    {
        "name": "NEC Boston-Washington - Weekday Southbound",
        # Use 50 wednesday
        "script": "./list_trains.py",
        "day": "weekday",
        "sort": ["PHL", "BOS", "NYP", "NYP", "WAS", "NYP", "PHL", "PHL", "RNK", "PHL", "NPN", "PHL", "RNK"],
        "csv": SPECS_DIR / "nec-bos-was-weekday-sb.csv",
        "ref_weekday": "wednesday",
        "spec": "nec-bos-was.list",
    },
    {
        "name": "NEC Boston-Washington - Weekday Northbound",
        "script": "./list_trains.py",
        "day": "weekday",
        "sort": ["PHL", "NYP", "BOS", "WAS", "NYP", "PHL", "NYP", "RNK", "PHL", "NPN", "PHL", "RNK", "PHL"],
        "csv": SPECS_DIR / "nec-bos-was-weekday-nb.csv",
        "ref_weekday": "wednesday",
        "spec": "nec-bos-was.list",
    },
    {
        "name": "NEC Boston-Washington - Saturday Southbound",
        "script": "./list_trains.py",
        "day": "saturday",
        "sort": ["PHL", "BOS", "NYP", "NYP", "WAS", "NYP", "PHL", "PHL", "RNK", "PHL", "NPN", "PHL", "RNK"],
        "csv": SPECS_DIR / "nec-bos-was-saturday-sb.csv",
        "ref_weekday": "saturday",
        "spec": "nec-bos-was.list",
    },
    {
        "name": "NEC Boston-Washington - Saturday Northbound",
        # For Saturday NB Crescent, use '20 Saturday / PHL'.
        # For Saturday NB Silver Meteor, use '98 Friday / PHL'.
        # Ignore 50 because it operates on the NEC Sundays.
        "script": "./list_trains.py",
        "day": "saturday",
        "sort": ["PHL", "NYP", "BOS", "WAS", "NYP", "PHL", "NYP", "RNK", "PHL", "NPN", "PHL", "RNK", "PHL"],
        "csv": SPECS_DIR / "nec-bos-was-saturday-nb.csv",
        "ref_weekday": "saturday",
        "ignore_trains": ['50'],
        "spec": "nec-bos-was.list",
    },
    {
        "name": "NEC Boston-Washington - Sunday Southbound",
        # Use 51 Sunday
        "script": "./list_trains.py",
        "day": "sunday",
        "sort": ["PHL", "BOS", "NYP", "NYP", "WAS", "NYP", "PHL", "PHL", "RNK", "PHL", "NPN", "PHL", "RNK"],
        "csv": SPECS_DIR / "nec-bos-was-sunday-sb.csv",
        "ref_weekday": "sunday",
        "spec": "nec-bos-was.list",
    },
    {
        "name": "NEC Boston-Washington - Sunday Northbound",
        # For Sunday NB Crescent, use '20 Saturday / PHL' (check with N.N. - correct data by I'm confused)
        # For Sunday NB Silver Meteor, use '98 Saturday / PHL'.
        # Include 50 in spec file because it operates on the NEC Sundays.
        "script": "./list_trains.py",
        "day": "sunday",
        "sort": ["PHL", "NYP", "BOS", "WAS", "NYP", "PHL", "NYP", "RNK", "PHL", "NPN", "PHL", "RNK", "PHL"],
        "csv": SPECS_DIR / "nec-bos-was-sunday-nb.csv",
        "ref_weekday": "sunday",
        "allowed_csv_trains": ['50'],
        "spec": "nec-bos-was.list",
    },

    {
        "name": "Pennsylvanian",
        "day": None,
        "sort": ["NYP", "NYP", "PGH", "PGH", "NYP", "PGH", "CHI", "CHI", "PGH"],
        "csv": SPECS_DIR / "pennsylvanian.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Silver Service / Palmetto (Carolinas and Georgia)",
        "day": None,
        "sort": ["NYP", "NYP", "SAV", "SAV", "NYP", "NYP", "RGH", "RGH", "NYP", "WAS", "SAV", "SAV", "WAS", "NYP", "SAV", "SAV", "NYP"],
        "csv": SPECS_DIR / "silver-service-1.csv",
        "ref_weekday": "tuesday",
        "spec": "silver-service.list",
    },
    {
        "name": "Silver Service (Florida)",
        "day": None,
        "sort": ["SAV", "SAV", "MIA", "MIA", "SAV"],
        "csv": SPECS_DIR / "silver-service-2.csv",
        "ref_weekday": "tuesday",
        "spec": "silver-service.list",
    },

    {
        "name": "Southwest Chief",
        "day": None,
        "sort": ["CHI", "CHI", "LAX", "LAX", "CHI"],
        "csv": SPECS_DIR / "southwest-chief.csv",
        "ref_weekday": "tuesday",
        "ignore_trains": ['421', '422']
    },

    {
        "name": "Sunset Limited",
        "day": None,
        "sort": ["NOL", "NOL", "LAX", "LAX", "NOL"],
        "csv": SPECS_DIR / "sunset-limited.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Texas Eagle",
        "day": None,
        "sort": ["CHI", "CHI", "LRK", "LRK", "CHI", "LRK", "LAX", "LAX", "LRK"],
        "csv": SPECS_DIR / "texas-eagle.csv",
        "ref_weekday": "tuesday",
    },

    {
        "name": "Valley Flyer & Vermonter - Weekday",
        "day": "weekday",
        "sort": ["GFD", "GFD", "SPG", "SPG", "GFD", "GFD", "NHV", "NHV", "GFD"],
        "csv": SPECS_DIR / "valley-flyer-vermonter-weekday.csv",
        "ref_weekday": "tuesday",
        # 125 is added in the spec file for cross-platform connection
        "ignore_trains": ['125'],
        "spec": "valley-flyer-vermonter.list",
    },
    {
        "name": "Valley Flyer & Vermonter - Weekend",
        "day": "weekend",
        "sort": ["GFD", "GFD", "SPG", "SPG", "GFD", "GFD", "NHV", "NHV", "GFD"],
        "csv": SPECS_DIR / "valley-flyer-vermonter-weekend.csv",
        "ref_weekday": "saturday",
        "spec": "valley-flyer-vermonter.list",
    },

    {
        "name": "Vermonter",
        "day": None,
        "sort": ["SAB", "SAB", "WAS", "WAS", "SAB"],
        "csv": SPECS_DIR / "vermonter.csv",
        "ref_weekday": "tuesday",
    },

    # This is a "split" Vermonter comprised of separate weekday and
    # weekend schedule pages due to GTFS oddities.
    {
        "name": "Vermonter - Weekday",
        "day": "weekday",
        "sort": ["SAB", "SAB", "WAS", "WAS", "SAB"],
        "csv": SPECS_DIR / "vermonter-split-weekday.csv",
        "ref_weekday": "tuesday",
        "spec": "vermonter-split.list",
    },
    {
        "name": "Vermonter - Weekend",
        "day": "weekend",
        "sort": ["SAB", "SAB", "WAS", "WAS", "SAB"],
        "csv": SPECS_DIR / "vermonter-split-weekend.csv",
        "ref_weekday": "saturday",
        "spec": "vermonter-split.list",
    },


    {
        "name": "Virginia Services (Richmond - Weekday Southbound)",
        "day": "weekday",
        "sort": ["RVR", "WAS", "RVR"],
        "csv": SPECS_DIR / "richmond-weekday-sb.csv",
        "ref_weekday": "tuesday",
        "spec": "virginia-services.list",
    },
    {
        "name": "Virginia Services (Richmond - Weekday Northbound)",
        "day": "weekday",
        "sort": ["RVR", "RVR", "WAS"],
        "csv": SPECS_DIR / "richmond-weekday-nb.csv",
        "ref_weekday": "tuesday",
        "spec": "virginia-services.list",
    },
    {
        "name": "Virginia Services (Richmond - Weekend Southbound)",
        "day": "weekend",
        "sort": ["RVR", "WAS", "RVR"],
        "csv": SPECS_DIR / "richmond-weekend-sb.csv",
        "ref_weekday": "saturday",
        "spec": "virginia-services.list",
    },
    {
        "name": "Virginia Services (Richmond - Saturday Northbound)",
        "day": "saturday",
        "sort": ["RVR", "RVR", "WAS"],
        "csv": SPECS_DIR / "richmond-saturday-nb.csv",
        "ref_weekday": "saturday",
        "spec": "virginia-services.list",
    },
    {
        "name": "Virginia Services (Richmond - Sunday Northbound)",
        "day": "sunday",
        "sort": ["RVR", "RVR", "WAS"],
        "csv": SPECS_DIR / "richmond-sunday-nb.csv",
        "ref_weekday": "sunday",
        "spec": "virginia-services.list",
    },
    {
        "name": "Virginia Services (Lynchburg-Roanoke - Southbound)",
        "day": None,
        "sort": ["RVR", "WAS", "CVS", "WAS", "LYH", "WAS", "RNK"],
        "csv": SPECS_DIR / "lynchburg-roanoke-sb.csv",
        "ref_weekday": "tuesday",
        "spec": "virginia-services.list",
    },
    {
        "name": "Virginia Services (Lynchburg-Roanoke - Northbound)",
        "day": None,
        "sort": ["RVR", "CVS", "WAS", "LYH", "WAS", "RNK", "WAS"],
        "csv": SPECS_DIR / "lynchburg-roanoke-nb.csv",
        "ref_weekday": "tuesday",
        "spec": "virginia-services.list",
    },

    {
        "name": "Winter Park Express",
        "day": None,
        "sort": ["DEN", "DEN", "WIP", "WIP", "DEN"],
        "csv": SPECS_DIR / "winter-park-express.csv",
        "ref_weekday": "tuesday",
        "ignore_trains": ['5', '6'],
        "mismatch_note": "Seasonal train: operates primarily during winter ski season; off-season mismatches are expected.",
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def check_gtfs_file_age() -> bool:
    """Checks GTFS file age. Prints a red warning if missing or >36h old, 
    otherwise prints a green 'OK' banner.
    Returns True if an age warning was triggered, False if OK.
    """
    if not GTFS_FILE_PATH.exists():
        msg = f"GTFS WARNING: Data file does not exist at {GTFS_FILE_PATH}"
        is_warning = True
    else:
        mtime = GTFS_FILE_PATH.stat().st_mtime
        age_seconds = time.time() - mtime
        age_hours = age_seconds / 3600.0

        if age_hours > GTFS_MAX_AGE_HOURS:
            msg = f"GTFS WARNING: GTFS file ({GTFS_FILE_PATH}) is {age_hours:.1f} hours old (exceeds {GTFS_MAX_AGE_HOURS}h threshold)."
            is_warning = True
        else:
            msg = f"GTFS DATA OK: Data file is current ({age_hours:.1f} hours old)."
            is_warning = False

    border = "*" * (len(msg) + 4)
    color = RED_BOLD if is_warning else GREEN_BOLD
    
    print(f"\n{color}{border}")
    print(f"{msg}")
    print(f"{border}{RESET}\n")
    
    return is_warning


def check_stations_file_age() -> bool:
    """Checks stations data file age. Prints a red warning if missing or >60 days old. 
    Returns True if an age warning was triggered, False if OK.
    """
    if not STATIONS_FILE_PATH.exists():
        msg = f"STATIONS DATA WARNING: Data file does not exist at {STATIONS_FILE_PATH}"
        is_warning = True
    else:
        mtime = STATIONS_FILE_PATH.stat().st_mtime
        age_seconds = time.time() - mtime
        age_days = age_seconds / 86400.0  # 24 * 3600 seconds per day

        if age_days > STATIONS_MAX_AGE_DAYS:
            msg = (
                f"STATIONS WARNING: STATIONS file ({STATIONS_FILE_PATH}) is {age_days:.1f} days old.\n"
                f"This exceeds the {STATIONS_MAX_AGE_DAYS}d threshold. You can run the command "
                f"'amtrak/json_stations.py download' to update Amtrak station data.\nIt will take "
                f"several hours to run to prevent requests from being blocked by the Amtrak web server."
            )
            is_warning = True
        else:
            msg = f"STATIONS DATA OK: Data file is current ({age_days:.1f} days old)."
            is_warning = False

    border = "*" * 65
    color = RED_BOLD if is_warning else GREEN_BOLD

    print(f"\n{color}{border}")
    print(f"{msg}")
    print(f"{border}{RESET}\n")

    return is_warning


def next_future_weekday(today: date, weekday_name: str, weeks_out: int = 2) -> date:
    target = WEEKDAYS[weekday_name.lower()]
    days_ahead = (target - today.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    return today + timedelta(days=days_ahead + 7 * (weeks_out - 1))


def update_toml_reference_date(csv_path: Path, ref_date_str: str) -> None:
    """Find matching .toml file and update its reference_date line."""
    toml_path = csv_path.with_suffix(".toml")
    if not toml_path.exists():
        print(f"TOML Notice: File not found ({toml_path.name})")
        return

    content = toml_path.read_text(encoding="utf-8")
    
    updated_content, count = re.subn(
        r'^(reference_date\s*=\s*)["\'][^"\']*["\']',
        rf'\1"{ref_date_str}"',
        content,
        flags=re.MULTILINE
    )

    if count > 0:
        if content != updated_content:
            toml_path.write_text(updated_content, encoding="utf-8")
            print(f"Updated TOML: {toml_path.name} (reference_date = \"{ref_date_str}\")")
        else:
            print(f"TOML up to date: {toml_path.name} (reference_date = \"{ref_date_str}\")")
    else:
        print(f"TOML Notice: 'reference_date' key not found in {toml_path.name}")


def sync_recovered_toml_dates(spec: str, good_date: str) -> None:
    """Update TOML file(s) for a recovered spec target."""
    if spec.endswith(".list"):
        list_path = SPECS_DIR / spec
        if list_path.exists():
            for line in list_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    csv_name = line if line.endswith(".csv") else f"{line}.csv"
                    update_toml_reference_date(SPECS_DIR / csv_name, good_date)
        else:
            print(f"TOML Sync Notice: Could not find list file '{list_path.name}'")
    else:
        csv_name = spec if spec.endswith(".csv") else f"{spec}.csv"
        update_toml_reference_date(SPECS_DIR / csv_name, good_date)


def run_list_trains(script_cmd: str, reference_date: str, day: Optional[str], sort_args: list[str]) -> str:
    cmd = shlex.split(script_cmd)
    cmd.extend(["--reference-date", reference_date])
    if day:
        cmd.extend(["--day", day])
    cmd.extend(["--sort"] + sort_args)

    print(f"Full list_trains command: {shlex.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            cwd=str(LIST_TRAINS_DIR),
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError:
        sys.exit(
            color_red(
                f"ERROR: could not find executable in '{script_cmd}' within {LIST_TRAINS_DIR}. "
                "Update LIST_TRAINS_DIR at the top of this script."
            )
        )
    except subprocess.CalledProcessError as e:
        sys.exit(
            color_red(
                f"ERROR: {script_cmd} exited with status {e.returncode}\n"
                f"stdout:\n{e.stdout}\nstderr:\n{e.stderr}"
            )
        )

    found_lines = [line for line in result.stdout.splitlines() if "found" in line]
    cleaned_lines = [line.replace("'", "").replace(" ", "") for line in found_lines]
    return "\n".join(cleaned_lines)


def validate_timetable_html(html_path: Path) -> list[str]:
    """Scans the generated HTML timetable file for problematic 3-character 
    all-CAPS station codes (e.g., 'WAS') appearing in days-of-week cells.
    Returns a list of warning message strings found.
    """
    warnings = []
    if not html_path.exists():
        print(f"HTML Validation Notice: File not found ({html_path.name})")
        return warnings

    try:
        with html_path.open("r", encoding="utf-8") as f:
            soup = BeautifulSoup(f, 'html.parser')
    except Exception as e:
        print(color_red(f"Error parsing HTML file {html_path.name}: {e}"))
        return warnings

    # Find ALL tables in the document (multi-page timetables have multiple tables)
    tables = soup.find_all('table', class_='tt-table')
    if not tables:
        return warnings

    pattern = re.compile(r'^[A-Z]{3}$')
    
    # Loop through every table across all pages
    for table_idx, table in enumerate(tables, start=1):
        dow_cells = table.find_all(class_='days-of-week-cell')
        if not dow_cells:
            continue

        for cell_idx, cell in enumerate(dow_cells):
            cell_text = cell.get_text(strip=True)
            if pattern.match(cell_text):
                # Extract row/col info from classes if available for precise reporting
                classes = cell.get('class', [])
                row_info = next((c for c in classes if c.startswith('row')), "unknown row")
                col_info = next((c for c in classes if c.startswith('col')), "")
                col_display = col_info.replace('col', '') if col_info else str(cell_idx + 1)
                
                msg = f"Invalid 3-letter code '{cell_text}' found in days-of-week cell (Page Table {table_idx}, {row_info}, Col {col_display})."
                warnings.append(msg)

    if warnings:
        print(color_red(f"  [HTML VALIDATION] Found {len(warnings)} problematic days-of-week cell(s) in {html_path.name}."))
    else:
        print(f"  [HTML VALIDATION] {html_path.name} passed days-of-week cell validation (0 issues).")

    return warnings


def create_timetable(spec: str, output_dir: Path, author: str, auto_recover: bool = False) -> Tuple[str, int, Optional[str]]:
    """Executes the timetable creation script for a given spec name or .list file.
    
    Returns tuple: (status, exit_code, recovered_date)
      status: "CREATED", "RECOVERED", or "FAILED"
    """
    base_cmd = [
        str(LIST_TRAINS_DIR / TIMETABLE_SCRIPT),
        "-o", str(output_dir),
        "--spec", spec,
        "-w", author,
    ]
    
    print(f"=== Generating Timetable: {spec} ===")
    print(f"Command: {shlex.join(base_cmd)}")
    
    try:
        result = subprocess.run(
            base_cmd,
            cwd=str(LIST_TRAINS_DIR),
            capture_output=True,
            text=True,
            check=True,
        )
        if result.stdout.strip():
            print(f"  stdout:\n{result.stdout.strip()}")
        print("Status: SUCCESS\n")
        return "CREATED", 0, None

    except FileNotFoundError:
        print(color_red(f"ERROR: Could not find timetable generator script: {LIST_TRAINS_DIR / TIMETABLE_SCRIPT}\n"))
        return "FAILED", 127, None

    except subprocess.CalledProcessError as e:
        stderr_output = e.stderr or ""
        
        # Optional auto-recovery logic
        if auto_recover and "No trip found for" in stderr_output:
            print(f"\n[AUTO-RECOVERY] Detected 'No trip found' error for '{spec}'. Searching for a good date...")
            
            search_cmd = base_cmd + ["--search", "14"]
            print(f"Executing search: {shlex.join(search_cmd)}")
            
            try:
                search_result = subprocess.run(
                    search_cmd,
                    cwd=str(LIST_TRAINS_DIR),
                    capture_output=True,
                    text=True,
                    check=True,
                )
                
                # Parse output for "Found good date YYYYMMDD"
                match = re.search(r"Found good date\s+(\d{8})", search_result.stdout)
                
                if match:
                    good_date = match.group(1)
                    print(f"[AUTO-RECOVERY] Found valid reference date: {good_date}")
                    
                    print(f"[AUTO-RECOVERY] Updating TOML reference date(s) to {good_date}...")
                    sync_recovered_toml_dates(spec, good_date)
                    
                    retry_cmd = base_cmd + ["--reference-date", good_date]
                    print(f"Retrying original command with --reference-date {good_date}...")
                    
                    retry_result = subprocess.run(
                        retry_cmd,
                        cwd=str(LIST_TRAINS_DIR),
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    if retry_result.stdout.strip():
                        print(f"  stdout:\n{retry_result.stdout.strip()}")
                    print("Status: SUCCESS (Recovered)\n")
                    return "RECOVERED", 0, good_date
                else:
                    print(color_red(f"[AUTO-RECOVERY FAILED] Could not extract date from search output:\n{search_result.stdout}"))

            except subprocess.CalledProcessError as search_err:
                print(color_red(f"[AUTO-RECOVERY FAILED] Search or retry command failed."))
                if search_err.stderr:
                    print(color_red(f"  stderr:\n{search_err.stderr}"))

        # Regular failure output
        print(color_red(f"ERROR: Timetable generation failed for {spec} (exit status {e.returncode})"))
        if e.stdout:
            print(f"  stdout:\n{e.stdout}")
        if stderr_output:
            print(color_red(f"  stderr:\n{stderr_output}"))
        print()
        return "FAILED", e.returncode, None


def extract_train_numbers(text: str, ignore_2000s: bool = False) -> list[str]:
    """Extract train numbers while maintaining original sequence order."""
    trains = re.findall(r"\d+", text)
    if ignore_2000s:
        trains = [t for t in trains if not re.match(r"^2\d{3}$", t)]
    # Preserve order while removing duplicate sequence occurrences
    return list(dict.fromkeys(trains))


def get_csv_first_line_trains(csv_path: Path, ignore_2000s: bool = False) -> list[str]:
    """Extract train numbers from CSV first line while maintaining sequence order."""
    if not csv_path.exists():
        sys.exit(color_red(f"ERROR: CSV file not found: {csv_path}"))

    with csv_path.open("r", newline="") as f:
        first_line = f.readline()

    return extract_train_numbers(first_line, ignore_2000s=ignore_2000s)


def run_check(idx: int, check: dict, today: date, weeks_out: int = 2) -> bool:
    script_cmd = check.get("script", "./list_trains.py")
    day = check.get("day")
    ref_weekday = check["ref_weekday"].lower()
    ref_date = next_future_weekday(today, ref_weekday, weeks_out)
    ref_date_str = ref_date.strftime("%Y%m%d")
    ignore_trains = set(str(t) for t in check.get("ignore_trains", []))
    allowed_csv_trains = set(str(t) for t in check.get("allowed_csv_trains", []))
    ignore_2000s = check.get("ignore_2000s", False)
    mismatch_note = check.get("mismatch_note")

    print(f"=== [{idx}] {check['name']} ===")
    print(f"Reference date: {ref_date_str} ({ref_date.strftime('%A')})")
    if day:
        print(f"Day filter: {day}")
    print(f"CSV: {check['csv']}")
    
    update_toml_reference_date(check["csv"], ref_date_str)

    if ignore_trains:
        print(f"Ignoring train(s): {sorted(ignore_trains, key=int)}")
    if allowed_csv_trains:
        print(f"Allowed CSV-only train(s): {sorted(allowed_csv_trains, key=int)}")
    if ignore_2000s:
        print("Ignoring 4-digit 2000-series train numbers (2000-2999)")

    raw_output = run_list_trains(script_cmd, ref_date_str, day, check["sort"])
    
    # Filter ignored trains while preserving sequence output order
    live_trains = [t for t in extract_train_numbers(raw_output, ignore_2000s=ignore_2000s) if t not in ignore_trains]
    csv_trains = [t for t in get_csv_first_line_trains(check["csv"], ignore_2000s=ignore_2000s) if t not in ignore_trains]

    cut_paste_trains = [f"{t} {ref_weekday}" for t in live_trains]

    print(f"Trains from {script_cmd}: {live_trains}")
    print(f"Trains from CSV first line: {csv_trains}")
    print(f"Trains for CSV cut & paste: [{','.join(cut_paste_trains)}]")

    live_set = set(live_trains)
    csv_set = set(csv_trains)

    added = live_set - csv_set
    removed = (csv_set - live_set) - allowed_csv_trains

    if not added and not removed:
        print("MATCH: Train numbers are identical.")
        matched = True
    else:
        print(color_red("MISMATCH DETECTED:"))
        if mismatch_note:
            print(f"  NOTE: {mismatch_note}")
        if added:
            print(color_red(f"  Added (in {script_cmd} but not CSV):   {sorted(added, key=int)}"))
        if removed:
            print(color_red(f"  Removed (in CSV but not {script_cmd}): {sorted(removed, key=int)}"))
        matched = False

    print()
    return matched


def parse_selected_checks(raw_args: list[str]) -> set[int]:
    """Parse list of strings containing integers, ranges (e.g. 28-33), or search terms."""
    selected_indices = set()
    total_checks = len(CHECKS)

    for item in raw_args:
        # Check if item is a range (e.g., 0-5)
        range_match = re.match(r"^(\d+)-(\d+)$", item)
        if range_match:
            start, end = map(int, range_match.groups())
            for i in range(start, end + 1):
                if 0 <= i < total_checks:
                    selected_indices.add(i)
                else:
                    print(f"Warning: Index {i} out of range (0..{total_checks-1}). Ignored.")
            continue

        # Check if item is a single digit/integer index (e.g., 3)
        if item.isdigit():
            idx = int(item)
            if 0 <= idx < total_checks:
                selected_indices.add(idx)
            else:
                print(f"Warning: Index {idx} out of range (0..{total_checks-1}). Ignored.")
            continue

        # Otherwise, treat as a text query (e.g., Acela)
        matched_any = False
        for idx, check in enumerate(CHECKS):
            if item.lower() in check["name"].lower():
                selected_indices.add(idx)
                matched_any = True
        if not matched_any:
            print(f"Warning: No check name matched query '{item}'. Ignored.")

    return selected_indices


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Validate spec file train numbers against live script output and optionally create timetables."
    )
    parser.add_argument(
        "-A", "--all",
        action="store_true",
        help="Run against all configured spec checks when -c/--check is not specified"
    )
    parser.add_argument(
        "-w", "--weeks-out",
        type=int,
        default=2,
        help="Number of weeks out to set the reference date (default: 2)"
    )
    parser.add_argument(
        "-c", "--check",
        nargs="+",
        metavar="TARGET",
        help="Specific check indices (e.g. 0 1 5), index range (e.g. 0-5), or text queries (e.g. Acela)"
    )
    parser.add_argument(
        "-m", "--mismatches-only",
        action="store_true",
        help="Only display MISMATCH entries in the final summary report"
    )
    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="List available checks with their index numbers and exit"
    )
    parser.add_argument(
        "-p", "--print-ok-files",
        action="store_true",
        help="Print filenames of .csv and .toml files for checks that passed validation"
    )
    parser.add_argument(
        "-r", "--run-create",
        action="store_true",
        help="Run timetable creation command for checks that pass validation"
    )
    parser.add_argument(
        "-g", "--group",
        action="store_true",
        help="Create timetable using group (.list) files if available, after validating all individual CSV files in that group"
    )
    parser.add_argument(
        "-a", "--auto-recover",
        action="store_true",
        help="Automatically search for a valid reference date and retry if a timetable creation fails with 'No trip found'"
    )
    parser.add_argument(
        "--combine-pdfs",
        action="store_true",
        help="Combine separate PDF files for .list spec files (requires -r and -a, but don't include -g)"
    )
    parser.add_argument(
       "--combine-htmls",
        action="store_true",
        help="Combine separate HTML pages for .list spec files (requires -r and -a, but don't include -g) - NOTE: this requires 'gs' on linux"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Output directory for generated timetables (default: {DEFAULT_OUTPUT_DIR})"
    )
    parser.add_argument(
        "--author",
        type=str,
        default=DEFAULT_AUTHOR,
        help="Author credit string passed to timetable script"
    )

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()

    # Initial GTFS status check at script startup
    check_gtfs_file_age()

    # Initial stations data status check at script startup
    check_stations_file_age()

    if args.list:
        print("Available Checks:")
        for idx, check in enumerate(CHECKS):
            print(f"  [{idx:2d}] {check['name']}")
        sys.exit(0)

    if args.check:
        target_indices = sorted(parse_selected_checks(args.check))
        if not target_indices:
            sys.exit(color_red("ERROR: No valid checks selected."))
        checks_to_run = [(i, CHECKS[i]) for i in target_indices]
    elif args.all:
        checks_to_run = list(enumerate(CHECKS))
    else:
        print(color_red("ERROR: Specify -c/--check targets or pass -A/--all to run all checks.\n"))
        parser.print_help()
        sys.exit(1)

    today = date.today()
    print(f"Today: {today.isoformat()}")
    print(f"Checking {args.weeks_out} week(s) out\n")

    results = {}
    ok_filenames = set()

    list_spec_groups = {} # Maps .list spec names to lists of generated PDF paths

    # Map group specs to all their member CSV stems across CHECKS
    group_to_checks = {}
    for check_item in CHECKS:
        spec = check_item.get("spec")
        if spec and spec.endswith(".list"):
            group_to_checks.setdefault(spec, []).append(check_item["csv"].stem)

    for idx, check in checks_to_run:
        matched = run_check(
            idx,
            check,
            today,
            weeks_out=args.weeks_out
        )
        results[f"[{idx:2d}] {check['name']}"] = matched
        
        csv_stem = check["csv"].stem
        group_spec = check.get("spec")
        
        # Track .list group associations for PDF/HTML combination
        if group_spec and group_spec.endswith(".list"):
            pdf_path = args.output_dir / f"{csv_stem}.pdf"
            list_spec_groups.setdefault(group_spec, []).append(pdf_path)

        if matched:
            ok_filenames.add(check["csv"].name)
            ok_filenames.add(check["csv"].with_suffix(".toml").name)

    # Determine specs to create based on default (individual) vs group (-g) mode
    specs_to_create = []
    skipped_specs = []

    if args.run_create:
        if args.group:
            # Group mode (-g): Create timetable using group spec if all member CSVs passed validation
            target_group_specs = set()
            for idx, check in checks_to_run:
                if results.get(f"[{idx:2d}] {check['name']}"):
                    gspec = check.get("spec")
                    if gspec and gspec.endswith(".list"):
                        target_group_specs.add(gspec)
                    elif not gspec:
                        if check["csv"].stem not in specs_to_create:
                            specs_to_create.append(check["csv"].stem)

            for gspec in target_group_specs:
                member_stems = group_to_checks.get(gspec, [])
                all_members_passed = True
                for stem in member_stems:
                    stem_passed = False
                    for c_idx, c_item in enumerate(CHECKS):
                        if c_item["csv"].stem == stem:
                            c_key = f"[{c_idx:2d}] {c_item['name']}"
                            if results.get(c_key) is True:
                                stem_passed = True
                                break
                    if not stem_passed:
                        all_members_passed = False
                        break

                if all_members_passed:
                    if gspec not in specs_to_create:
                        specs_to_create.append(gspec)
                else:
                    print(f"  [NOTICE] Group spec '{gspec}' skipped because not all individual CSV files in this group passed validation.")
                    skipped_specs.append(gspec)
        else:
            # Default mode: Individual CSV spec for each passing check
            for idx, check in checks_to_run:
                if results.get(f"[{idx:2d}] {check['name']}"):
                    csv_stem = check["csv"].stem
                    if csv_stem not in specs_to_create:
                        specs_to_create.append(csv_stem)
                else:
                    skipped_specs.append(check["csv"].stem)

    # Optional Timetable Generation & HTML Validation Phase
    created_timetables = []
    failed_generations = []
    html_warnings_collection = []

    if args.run_create:
        print("=== Running Timetable Generation Phase ===")
        if not specs_to_create:
            print("  No validated spec files available to build timetables.\n")
        else:
            for spec_target in specs_to_create:
                status, code, recovered_date = create_timetable(
                    spec_target,
                    args.output_dir,
                    args.author,
                    auto_recover=args.auto_recover
                )
                if status in ("CREATED", "RECOVERED"):
                    created_timetables.append((spec_target, status, recovered_date))
                    
                    # Validate the generated HTML output file for problematic cells
                    html_file = args.output_dir / f"{spec_target}.html"
                    print(f"Validating HTML cell output for: {html_file.name}")
                    file_warnings = validate_timetable_html(html_file)
                    for warning in file_warnings:
                        html_warnings_collection.append((spec_target, warning))
                else:
                    failed_generations.append((spec_target, code))

    print("")
    print("=== HTML Validation Problems (check 'days' frequency [Daily, Mo-Fr, etc]. ===")
    if html_warnings_collection:
        for spec, warning_msg in html_warnings_collection:
            print(color_red(f"  [{spec}.html] {warning_msg}"))
    else:
        print("  No HTML validation issues found.")

    # ---------------------------------------------------------------------------
    # PDF Combination Phase (Restricted to .list spec files)
    # ---------------------------------------------------------------------------
    if args.combine_pdfs:
        if args.run_create and args.auto_recover:
            print("\n=== Combining PDF Files for .list Specs ===")
            if not list_spec_groups:
                print("  No .list spec files found among the processed checks.")
            else:
                for list_spec, pdf_paths in list_spec_groups.items():
                    base_name = Path(list_spec).stem
                    output_pdf = args.output_dir / f"{base_name}.pdf"
                    
                    # Filter paths that actually exist on disk
                    valid_pdfs = [p for p in pdf_paths if p.exists()]
                    
                    if not valid_pdfs:
                        print(f"  [SKIP] No generated PDFs found for {list_spec}")
                        continue
                    
                    # Construct Ghostscript command: gs -dNOPAUSE -sDEVICE=pdfwrite -sOUTPUTFILE=... -dBATCH inputs...
                    gs_cmd = [
                        "gs",
                        "-dNOPAUSE",
                        "-sDEVICE=pdfwrite",
                        f"-sOUTPUTFILE={output_pdf}",
                        "-dBATCH"
                    ] + [str(p) for p in valid_pdfs]
                    
                    print(f"Executing: {shlex.join(gs_cmd)}")
                    try:
                        gs_result = subprocess.run(
                            gs_cmd,
                            capture_output=True,
                            text=True,
                            check=True
                        )
                        print(f"  [SUCCESS] Combined into {output_pdf.name}")
                    except subprocess.CalledProcessError as gs_err:
                        print(color_red(f"  [ERROR] Ghostscript failed for {base_name}.pdf (exit code {gs_err.returncode})"))
                        if gs_err.stderr:
                            print(color_red(f"    stderr:\n{gs_err.stderr}"))
                    except FileNotFoundError:
                        print(color_red("  [ERROR] Ghostscript ('gs') binary not found in system path."))
        else:
            missing_flags = []
            if not args.run_create: missing_flags.append("-r")
            if not args.auto_recover: missing_flags.append("-a")
            
            print(f"\nLOG ENTRY: '--combine-pdfs' was requested, but missing required argument(s): {', '.join(missing_flags)}. Skipping PDF combination and continuing.")

    # ---------------------------------------------------------------------------
    # HTML Combination Phase (Restricted to .list spec files)
    # ---------------------------------------------------------------------------
    if args.combine_htmls:
        if args.run_create and args.auto_recover:
            print("\n=== Combining HTML Files for .list Specs ===")
            if not list_spec_groups:
                print("  No .list spec files found among the processed checks.")
            else:
                for list_spec, pdf_paths in list_spec_groups.items():
                    base_name = Path(list_spec).stem
                    output_html = args.output_dir / f"{base_name}.html"

                    # Derive the corresponding HTML paths from the PDF paths
                    html_paths = [p.with_suffix(".html") for p in pdf_paths]

                    # Filter paths that actually exist on disk
                    valid_htmls = [p for p in html_paths if p.exists()]

                    if not valid_htmls:
                        print(f"  [SKIP] No generated HTML files found for {list_spec}")
                        continue

                    print(f"Combining {len(valid_htmls)} HTML files into {output_html.name}...")
                    try:
                        combined_content = []
                        all_page_css = []
                        
                        # Read the head/boilerplate from the first valid HTML file with safe encoding fallback
                        first_content = ""
                        for enc in ("utf-8", "latin-1"):
                            try:
                                with open(valid_htmls[0], "r", encoding=enc, errors="replace") as f:
                                    first_content = f.read()
                                break
                            except Exception:
                                continue

                        # Extract page-specific CSS from ALL valid files
                        for html_path in valid_htmls:
                            file_content = ""
                            for enc in ("utf-8", "latin-1"):
                                try:
                                    with open(html_path, "r", encoding=enc, errors="replace") as f:
                                        file_content = f.read()
                                    break
                                except Exception:
                                    continue
                            
                            # Find page-specific CSS block in this file
                            style_end_idx = file_content.lower().find("</style>")
                            if style_end_idx != -1:
                                style_content = file_content[:style_end_idx]
                                page_css_idx = style_content.find("/* Page specific CSS")
                                if page_css_idx != -1:
                                    all_page_css.append(style_content[page_css_idx:])

                        # Build the combined head section up to </head>
                        head_end_idx = first_content.lower().find("</head>")
                        if head_end_idx != -1:
                            # Find where </style> is in the first content so we can inject all page CSS before it closes
                            style_tag_end = first_content.lower().find("</style>")
                            if style_tag_end != -1:
                                base_style_part = first_content[:style_tag_end]
                                # Remove the first file's single page CSS if we are going to re-add all of them cleanly
                                clean_style_part = base_style_part.split("/* Page specific CSS")[0]
                                
                                new_style_block = clean_style_part + "\n" + "\n".join(all_page_css) + "\n</style>\n</head>\n<body>\n"
                                combined_content.append(first_content[:first_content.lower().find("<style>")] + new_style_block)
                            else:
                                combined_content.append(first_content[:head_end_idx + len("</head>")] + "\n<body>\n")
                        else:
                            combined_content.append("<!DOCTYPE html>\n<html>\n<head>\n<meta charset='utf-8'>\n</head>\n<body>\n")

                        # Extract and append the <section>...</section> block from each page file
                        for html_path in valid_htmls:
                            file_content = ""
                            for enc in ("utf-8", "latin-1"):
                                try:
                                    with open(html_path, "r", encoding=enc, errors="replace") as f:
                                        file_content = f.read()
                                    break
                                except Exception:
                                    continue

                            start = file_content.lower().find("<section")
                            end = file_content.lower().rfind("</section>") + len("</section>")
                            
                            if start != -1 and end != -1:
                                combined_content.append(file_content[start:end] + "\n")
                            else:
                                body_start = file_content.lower().find("<body>")
                                body_end = file_content.lower().find("</body>")
                                if body_start != -1 and body_end != -1:
                                    body_content_start = body_start + len("<body>")
                                    combined_content.append(file_content[body_content_start:body_end] + "\n")
                                else:
                                    combined_content.append(file_content + "\n")

                        # Add closing tags
                        combined_content.append("</body>\n</html>")

                        # Write out the merged file
                        with open(output_html, "w", encoding="utf-8") as out_f:
                            out_f.writelines(combined_content)

                        print(f"  [SUCCESS] Combined into {output_html.name}")

                    except Exception as html_err:
                        print(color_red(f"  [ERROR] Failed to combine HTML files for {base_name}.html: {html_err}"))

        else:
            missing_flags = []
            if not args.run_create: missing_flags.append("-r")
            if not args.auto_recover: missing_flags.append("-a")

            print(f"\nLOG ENTRY: '--combine-htmls' was requested, but missing required argument(s): {', '.join(missing_flags)}. Skipping HTML combination and continuing.")

    print("")
    print("")
    print("=== Processing Summary ===")
    all_ok = True
    mismatches_found = False

    for name, ok in results.items():
        if not ok:
            all_ok = False
            mismatches_found = True
            print(color_red(f"  [MISMATCH] {name}"))
        elif not args.mismatches_only:
            print(f"  [OK]       {name}")

    if args.mismatches_only and not mismatches_found:
        print("  All selected checks matched successfully (0 mismatches).")

    if args.print_ok_files:
        print("\n=== Validated Spec Files (Ready to Upload to GitHub) ===")
        if ok_filenames:
            for filename in sorted(ok_filenames):
                print(filename)
        else:
            print("  No files passed validation.")

    if args.run_create:
        print("\n=== Generated Timetables ===")
        if created_timetables:
            for spec, status, recovered_date in created_timetables:
                if status == "RECOVERED":
                    print(f"  [RECOVERED] {spec} (Auto-fixed reference date: {recovered_date})")
                else:
                    print(f"  [CREATED]   {spec}")
        else:
            print("  No timetables were successfully created.")

        if failed_generations:
            print("\n=== FAILED Timetable Generations ===")
            for spec, code in failed_generations:
                print(color_red(f"  [FAILED]    {spec} (Exit Status: {code})"))

        print("\n=== Skipped Timetables ===")
        if skipped_specs:
            for spec in skipped_specs:
                print(f"  [SKIPPED]   {spec}")
        else:
            print("  No timetables were skipped.")

        print("\n=== HTML Validation Problems (check 'days' frequency [Daily, Mo-Fr, etc]. ===")
        if html_warnings_collection:
            for spec, warning_msg in html_warnings_collection:
                print(color_red(f"  [{spec}.html] {warning_msg}"))
        else:
            print("  No HTML validation issues found.")

    # Final GTFS status check at conclusion
    check_gtfs_file_age()

    # Final stations data status check at conclusion
    check_stations_file_age()

    overall_success = all_ok and len(failed_generations) == 0
    sys.exit(0 if overall_success else 1)


if __name__ == "__main__":
    main()
