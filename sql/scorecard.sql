SELECT count(*) AS scheduled,
       sum(critical) AS critical,
       sum(final > due) AS late,
       sum(critical AND final > due) AS critical_late,
       sum(base > due AND final <= due) AS avoided,
       sum(critical AND base > due AND final <= due) AS critical_avoided,
       sum(action != 'none') AS actions,
       sum(action = 'warning' AND base <= due) AS unnecessary_warnings,
       sum(action = 'warning' AND base > due AND final > due) AS warnings_still_late,
       sum(minutes) AS manual_minutes
FROM events;
