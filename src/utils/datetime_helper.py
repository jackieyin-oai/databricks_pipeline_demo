from typing import Literal

def find_quarter_date(date: str,
                      quarter_int: int,
                      day: Literal["start", "end"] = "start") -> str:
   """
   Give a date string in 'YYYY-MM-DD' format, return the quarter int from the current date.
   quarter_int: 0, -1, -2, -3, 1, 2, 3,... means current, last, last last, next, next next, ... quarter
   day: "start" or "end" means start or end of the quarter
   """
   from datetime import timedelta

   dt = __to_date(date)
   quarter_start_month = ((dt.month - 1) // 3) * 3 + 1
   curr_quarter_start = dt.replace(month=quarter_start_month, day=1)
   target_quarter_start = __add_months(curr_quarter_start, quarter_int * 3)

   if day == "start":
      return target_quarter_start.isoformat()

   next_quarter_start = __add_months(target_quarter_start, 3)
   return (next_quarter_start - timedelta(days=1)).isoformat()

def cal_days_until_cur_quarter_end(date:str) -> int:
    """
    Give a date string in 'YYYY-MM-DD' format, return the number of days until the end of the current quarter
    """
    from datetime import datetime

    dt = __to_date(date)
    quarter_end = datetime.strptime(
        find_quarter_date(date, quarter_int=0, day="end"),
        "%Y-%m-%d"
    ).date()
    return (quarter_end - dt).days


def __to_date(date_str: str):
    from datetime import datetime
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def __add_months(dt, months: int):
    year = dt.year + (dt.month - 1 + months) // 12
    month = (dt.month - 1 + months) % 12 + 1
    return dt.replace(year=year, month=month, day=1)
