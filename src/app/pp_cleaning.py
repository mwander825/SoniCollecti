import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)
from pandas.api.types import is_datetime64_any_dtype as is_datetime
from jellyfish import levenshtein_distance
from datetime import datetime
import time
import pandas as pd
import json
import numpy as np
from typing import Union
import re
import glob
from pathlib import Path
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', 1000)

d_match = re.compile(r"\:")
year_match = re.compile(r"[0-9]{4}")
unc_quote_match = re.compile(r"[’]")
unc_dquote_match = re.compile(r"[“”]")
unc_quest_match = re.compile(r"[？]")
unc_excl_match = re.compile(r"[！]")
unc_ell_match = re.compile(r"[…]")
unc_dash_match = re.compile(r"[–‐—]")

try:
    root_dir = Path(__file__).parents[2]
except NameError as e:
    root_dir = Path(".")

data_dir = root_dir / "data"
with open(root_dir / "header_settings.json", "r") as file:
    header_cols = json.load(file)


def replace_unicode_specials(s: str) -> str:
    return unc_dash_match.sub('-',
           unc_ell_match.sub('...',
           unc_excl_match.sub('!',
           unc_quest_match.sub('?',
           unc_dquote_match.sub('"',
           unc_quote_match.sub("'", s)
           ))))) if s not in {pd.NA, np.nan, None} else s

def time_convert_s(time_series: pd.Series) -> pd.Series:
    # is it already a datetime?
    if is_datetime(time_series):
        return time_series
    elif time_series.dtype == "O":
        # some datetime string
        time_series_dt = pd.to_datetime(time_series)
    elif time_series.dtype == "int64":
        # Unix timestamp
        # check for milliseconds / seconds bodge
        time_series_dt = time_series.apply(lambda ts: pd.Timestamp(ts))
        if not all(time_series_dt.dt.year >= 2000):
            # Unix timestamp was in milliseconds (probably?)
            time_series_dt = time_series.apply(lambda ts: pd.Timestamp(ts, unit="ms"))
    else:
        return time_series
    return time_series_dt

def standardize_clean(dff: pd.DataFrame, header_cols: dict) -> pd.DataFrame:
    quoted_fields = ["artist", "title", "album", "album_artist", "genre"]

    # rename columns
    dff = dff.rename(columns={dff.columns[v]: k for k,v in header_cols.items()})

    # # double quote quoted fields
    # for col in [qf for qf in quoted_fields if qf in dff.columns]:
    #     dff.loc[:, col] = dff.loc[:, col].astype(str).apply(lambda s: f'"{s}"')

    # unicode specials
    dff["artist"] = dff["artist"].apply(replace_unicode_specials)
    dff["title"] = dff["title"].apply(replace_unicode_specials)
    dff["album"] = dff["album"].apply(replace_unicode_specials)
    dff["album_artist"] = dff["album_artist"].apply(replace_unicode_specials)

    # event times
    # FOR NOW OR FOREVER
    dff["time_local"] = np.nan
    # dff["time_local"] = time_convert_s(dff["time_local"])
    dff["time_gmt"] = time_convert_s(dff["time_gmt"])

    # duration times
    # convert to milliseconds int
    if dff["duration"].dtype == "O":
        dff["duration"] = dff["duration"].apply(lambda t: datetime.strptime(t, "%M:%S.%f")
                                              if len(d_match.findall(t)) == 1
                                              else datetime.strptime(t, "%H:%M:%S.%f")) \
                                       .apply(lambda dt: int(dt.hour * 60 * 60 * 1e3)
                                                         + int(dt.minute * 60 * 1e3)
                                                         + int(dt.second * 1e3)
                                                         + int(dt.microsecond / 1e3))
    else:
        # if it's actually in seconds and not milliseconds
        # certain songs (short songs) durations may not be picked up?
        # fill NA with 0 and fix later...
        dff["duration"] = dff["duration"].fillna(0).astype(int)
        if any((dff["duration"] < 1000) & (dff["duration"] > 0)):
            dff["duration"] = dff["duration"] * 1000

    # year
    # sometimes a date...
    try:
        dff["release_year"] = dff["release_year"].apply(lambda y: int(year_match.findall(y)[0]))
    except KeyError as e:
        pass
        # print(e)

    # artist name fix
    # lowercasing and uppercasing
    # pandas UNIQUE is sorted...
    unq_artist = list(dff["artist"].unique())
    for i, artist_name in enumerate(unq_artist):
        artist_name_lower = artist_name.lower()
        for sub_i, sub_artist_name in enumerate(unq_artist):
            sub_artist_name_lower = sub_artist_name.lower()

            # same without case differences, just revert to the first occurrence
            if (artist_name != sub_artist_name) and (levenshtein_distance(artist_name_lower, sub_artist_name_lower) == 0):
                dff.loc[:, "artist"] = dff.loc[:, "artist"].str.replace(sub_artist_name, artist_name)
                print(artist_name, sub_artist_name)
                unq_artist.pop(sub_i)
                unq_artist.pop(i)

    return dff

def load_data():
    start_time = time.time()
    # header_cols based on filenames
    # matching filenames
    for idx, db in enumerate(glob.glob((root_dir / "data/*.csv").as_posix())):
        file_path = Path(db)
        file_name = file_path.stem
        file_key = [k for k in header_cols.keys() if k in file_name][0]
        print(file_path)
        if idx == 0:
            dff = standardize_clean(pd.read_csv(file_path), header_cols=header_cols[file_key])
        else:
            dff = pd.concat((dff, standardize_clean(pd.read_csv(file_path), header_cols=header_cols[file_key])))
    end_time = time.time()
    print(f"Data loaded in {round(end_time - start_time, 2)} s")
    print(dff.info())
    return dff.sort_values("time_gmt")

def write_data(dff: pd.DataFrame):
    combined_path = Path(data_dir / "combined")
    if not combined_path.is_dir():
        combined_path.mkdir()
    dff.to_csv(combined_path / "combined.csv", index=False)
    print(f"Combined dataframe written to {combined_path}/combined.csv\n")

if __name__ == "__main__":
    dff = load_data()
    write_data(dff)
    #dff = pd.read_csv("data/foobar2000.csv")
    # dff2 = pd.read_csv("data/pano_scrobbler.csv")
    #new_dff = standardize_clean(dff, header_cols["foobar2000"])