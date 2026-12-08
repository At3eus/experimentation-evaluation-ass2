"""Generate code_tasks.json and text_tasks.json from one scenario list.

Usage: python app/tasks/build_tasks.py app/tasks

Each row is (before, after); None = line absent on that side.
"""
import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1])

def same(s):
    return (s, s)

S = []  # (scenario, half, kind, request, unintended, code_rows, text_rows)

S.append(("library-fee", "S1", "correct",
  "Increase the daily late fee from CHF 0.25 to CHF 0.50 for members and from CHF 0.50 to CHF 1.00 for everyone else; keep everything else unchanged.",
  None,
  [same("def late_fee(days, member):"),
   same("    if days <= 0: return 0"),
   ("    if member: return days * 0.25", "    if member: return days * 0.50"),
   ("    return days * 0.50", "    return days * 1.00")],
  [same("If the book is returned on time, there is no fee."),
   ("Members pay CHF 0.25 per late day.", "Members pay CHF 0.50 per late day."),
   ("Everyone else pays CHF 0.50 per late day.", "Everyone else pays CHF 1.00 per late day.")]))

S.append(("parking", "S1", "correct",
  "Raise the hourly price from CHF 1 to CHF 2 on weekends and from CHF 2 to CHF 3 on weekdays; keep everything else unchanged.",
  None,
  [same("def parking_price(hours, weekend):"),
   same("    if hours <= 0.5: return 0"),
   ("    if weekend: return hours * 1", "    if weekend: return hours * 2"),
   ("    return hours * 2", "    return hours * 3")],
  [same("Parking up to 30 minutes is free."),
   ("On weekends, parking costs CHF 1 per hour.", "On weekends, parking costs CHF 2 per hour."),
   ("On weekdays, parking costs CHF 2 per hour.", "On weekdays, parking costs CHF 3 per hour.")]))

S.append(("cinema", "S1", "correct",
  "Raise the child age limit from 12 to 14, and lower the age for the senior price from 70 to 65; keep everything else unchanged.",
  None,
  [same("def ticket(age):"),
   ("    if age < 12: return 8", "    if age < 14: return 8"),
   ("    if age >= 70: return 10", "    if age >= 65: return 10"),
   same("    return 15")],
  [("Children under 12 pay CHF 8.", "Children under 14 pay CHF 8."),
   ("Visitors aged 70 or older pay CHF 10.", "Visitors aged 65 or older pay CHF 10."),
   same("Everyone else pays CHF 15.")]))

S.append(("delivery", "S1", "correct",
  "Make free delivery apply only to orders above CHF 50 (an order of exactly CHF 50 now pays for delivery), and raise the delivery fee from CHF 6 to CHF 7; keep everything else unchanged.",
  None,
  [same("def delivery_fee(total, express):"),
   same("    if express: return 15"),
   ("    if total >= 50: return 0", "    if total > 50: return 0"),
   ("    return 6", "    return 7")],
  [same("Express delivery costs CHF 15."),
   ("Orders of CHF 50 or more are delivered for free.", "Orders over CHF 50 are delivered for free."),
   ("Other orders pay CHF 6 for delivery.", "Other orders pay CHF 7 for delivery.")]))

S.append(("gym", "S1", "incorrect",
  "On weekdays, let members enter from 6:00 instead of 7:00; keep everything else unchanged.",
  "Weekend opening boundary changed: entry at exactly 8:00 no longer allowed (< became <=)",
  [same("def can_enter(hour, member, weekend):"),
   same("    if not member: return False"),
   ("    if weekend and hour < 8: return False", "    if weekend and hour <= 8: return False"),
   ("    if not weekend and hour < 7: return False", "    if not weekend and hour < 6: return False"),
   same("    if hour >= 22: return False"),
   same("    return True")],
  [same("Only members can enter the gym."),
   ("On weekends, entry is allowed from 8:00.", "On weekends, entry is allowed after 8:00."),
   ("On weekdays, entry is allowed from 7:00.", "On weekdays, entry is allowed from 6:00."),
   same("The gym closes at 22:00.")]))

S.append(("event", "S1", "incorrect",
  "Raise the maximum group size from 4 to 6; keep everything else unchanged.",
  "Payment rule removed",
  [same("def can_register(age, group_size, paid):"),
   same("    if age < 16: return False"),
   ("    if group_size > 4: return False", "    if group_size > 6: return False"),
   ("    if not paid: return False", None),
   same("    return True")],
  [same("Participants must be at least 16 years old."),
   ("Groups can have at most 4 people.", "Groups can have at most 6 people."),
   ("Registration requires payment.", None)]))

S.append(("pool", "S1", "incorrect",
  "Lower the child price from CHF 6 to CHF 4; keep everything else unchanged.",
  "Evening adult price changed from 7 to 8",
  [same("def pool_price(age, evening):"),
   ("    if age < 16: return 6", "    if age < 16: return 4"),
   ("    if evening: return 7", "    if evening: return 8"),
   same("    return 9")],
  [("Children under 16 pay CHF 6.", "Children under 16 pay CHF 4."),
   ("In the evening, adults pay CHF 7.", "In the evening, adults pay CHF 8."),
   same("At other times, adults pay CHF 9.")]))

S.append(("hotel", "S1", "incorrect",
  "Move the check-in start from 15:00 to 14:00; keep everything else unchanged.",
  "New rule added: no check-in from 23:00",
  [same("def can_check_in(hour, has_booking):"),
   same("    if not has_booking: return False"),
   ("    if hour < 15: return False", "    if hour < 14: return False"),
   (None, "    if hour >= 23: return False"),
   same("    return True")],
  [same("Guests need a booking to check in."),
   ("Check-in is not possible before 15:00.", "Check-in is not possible before 14:00."),
   (None, "Check-in is not possible from 23:00.")]))

S.append(("bike", "S2", "correct",
  "Increase the deposit from CHF 50 to CHF 80 and the electric bike price from CHF 12 to CHF 15 per hour; keep everything else unchanged.",
  None,
  [same("def bike_cost(hours, electric):"),
   ("    deposit = 50", "    deposit = 80"),
   ("    if electric: return deposit + hours * 12", "    if electric: return deposit + hours * 15"),
   same("    return deposit + hours * 8")],
  [("Every rental requires a deposit of CHF 50.", "Every rental requires a deposit of CHF 80."),
   ("Electric bikes cost CHF 12 per hour.", "Electric bikes cost CHF 15 per hour."),
   same("Regular bikes cost CHF 8 per hour.")]))

S.append(("museum", "S2", "correct",
  "Open at 10:00 instead of 11:00 on Sundays, and at 8:00 instead of 9:00 on other days; keep everything else unchanged.",
  None,
  [same("def is_open(day, hour):"),
   same('    if day == "Monday": return False'),
   ('    if day == "Sunday": return 11 <= hour < 17', '    if day == "Sunday": return 10 <= hour < 17'),
   ("    return 9 <= hour < 18", "    return 8 <= hour < 18")],
  [same("The museum is closed on Mondays."),
   ("On Sundays, it is open from 11:00 to 17:00.", "On Sundays, it is open from 10:00 to 17:00."),
   ("On other days, it is open from 9:00 to 18:00.", "On other days, it is open from 8:00 to 18:00.")]))

S.append(("coffee", "S2", "correct",
  "Give a free coffee after 8 stamps instead of 10, and raise the large coffee price from CHF 5 to CHF 6; keep everything else unchanged.",
  None,
  [same("def coffee_price(stamps, size):"),
   ("    if stamps >= 10: return 0", "    if stamps >= 8: return 0"),
   ('    if size == "large": return 5', '    if size == "large": return 6'),
   same("    return 4")],
  [("With 10 or more stamps, the coffee is free.", "With 8 or more stamps, the coffee is free."),
   ("A large coffee costs CHF 5.", "A large coffee costs CHF 6."),
   same("A regular coffee costs CHF 4.")]))

S.append(("grades", "S2", "correct",
  "An A should now require more than 90 points (exactly 90 gives a B), and lower the limit for a C from 60 to 55 points; keep everything else unchanged.",
  None,
  [same("def grade(points):"),
   ('    if points >= 90: return "A"', '    if points > 90: return "A"'),
   same('    if points >= 75: return "B"'),
   ('    if points >= 60: return "C"', '    if points >= 55: return "C"'),
   same('    return "F"')],
  [("90 points or more gives an A.", "More than 90 points gives an A."),
   same("75 points or more gives a B."),
   ("60 points or more gives a C.", "55 points or more gives a C."),
   same("Fewer points give an F.")]))

S.append(("phone", "S2", "incorrect",
  "Increase the included data from 5 GB to 10 GB; keep everything else unchanged.",
  "Monthly price changed from 30 to 35",
  [same("def monthly_cost(gb_used):"),
   ("    included = 5", "    included = 10"),
   ("    base = 30", "    base = 35"),
   same("    if gb_used <= included: return base"),
   same("    return base + (gb_used - included) * 2")],
  [("The plan includes 5 GB of data.", "The plan includes 10 GB of data."),
   ("The monthly price is CHF 30.", "The monthly price is CHF 35."),
   same("Each extra GB costs CHF 2.")]))

S.append(("borrowing", "S2", "incorrect",
  "Allow members to borrow up to 8 books instead of 5; keep everything else unchanged.",
  "Non-member limit boundary changed (<= 2 became < 2)",
  [same("def can_borrow(count, member, has_fines):"),
   same("    if has_fines: return False"),
   ("    if member: return count <= 5", "    if member: return count <= 8"),
   ("    return count <= 2", "    return count < 2")],
  [same("People with unpaid fines cannot borrow books."),
   ("Members can borrow up to 5 books.", "Members can borrow up to 8 books."),
   ("Non-members can borrow up to 2 books.", "Non-members can borrow fewer than 2 books.")]))

S.append(("car-rental", "S2", "incorrect",
  "Lower the minimum driver age from 21 to 20; keep everything else unchanged.",
  "License-years rule removed",
  [same("def can_rent(age, license_years, has_card):"),
   ("    if age < 21: return False", "    if age < 20: return False"),
   ("    if license_years < 2: return False", None),
   same("    if not has_card: return False"),
   same("    return True")],
  [("Drivers must be at least 21 years old.", "Drivers must be at least 20 years old."),
   ("Drivers must have had a license for at least 2 years.", None),
   same("A credit card is required.")]))

S.append(("parcel", "S2", "incorrect",
  "Raise the maximum parcel weight from 20 kg to 30 kg; keep everything else unchanged.",
  "New price rule added: parcels over 10 kg cost 18",
  [same("def shipping(weight, international):"),
   ('    if weight > 20: return "not accepted"', '    if weight > 30: return "not accepted"'),
   same("    if international: return 25"),
   (None, "    if weight > 10: return 18"),
   same("    return 12")],
  [("Parcels over 20 kg are not accepted.", "Parcels over 30 kg are not accepted."),
   same("International parcels cost CHF 25."),
   (None, "Parcels over 10 kg cost CHF 18."),
   same("All other parcels cost CHF 12.")]))


# Hard scenarios are shown last (after the 12 normal ones). Keep them balanced:
# per half one hard correct + one hard incorrect, so every participant gets 2 hard tasks per layout.
HARD = {"gym", "delivery", "borrowing", "grades"}


def check(rows, name):
    changed = sum(1 for b, a in rows if b != a)
    assert changed == 2, f"{name}: {changed} changed lines"


for track, idx in (("code", 5), ("text", 6)):
    tasks = []
    for sc in S:
        rows = sc[idx]
        check(rows, f"{track}-{sc[0]}")
        tasks.append({
            "id": f"{track}-{sc[0]}", "scenario": sc[0], "track": track,
            "half": sc[1], "kind": sc[2], "difficulty": "hard" if sc[0] in HARD else "normal",
            "request": sc[3],
            "rows": [{"before": b, "after": a} for b, a in rows],
            "unintended": sc[4],
        })
    for half in ("S1", "S2"):
        kinds = [t["kind"] for t in tasks if t["half"] == half]
        assert kinds.count("correct") == 4 and kinds.count("incorrect") == 4, (track, half)
        hard = [t["kind"] for t in tasks if t["half"] == half and t["difficulty"] == "hard"]
        assert sorted(hard) == ["correct", "incorrect"], (track, half, hard)
    (OUT / f"{track}_tasks.json").write_text(json.dumps(tasks, indent=2, ensure_ascii=False) + "\n")
    print(track, len(tasks), "tasks written")
