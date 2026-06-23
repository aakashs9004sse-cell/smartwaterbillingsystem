import csv
import json
from abc import ABC, abstractmethod
from datetime import datetime
from tariff_loader import load_tariff

# Custom Exceptions
class InvalidCategoryError(Exception):
    pass

class NegativeConsumptionError(Exception):
    pass

# Base Class
class WaterConsumer(ABC):
    def __init__(self, cid, consumption, due):
        self.cid = cid
        self.consumption = float(consumption)
        self.due = due

    @abstractmethod
    def compute_bill(self):
        pass

# Residential
class ResidentialConsumer(WaterConsumer):
    def __init__(self, cid, consumption, due, tariff):
        super().__init__(cid, consumption, due)
        self.tariff = tariff

    def compute_bill(self):
        return calculate(self.consumption, self.tariff)

# Commercial
class CommercialConsumer(WaterConsumer):
    def __init__(self, cid, consumption, due, tariff):
        super().__init__(cid, consumption, due)
        self.tariff = tariff

    def compute_bill(self):
        return calculate(self.consumption, self.tariff)

# Industrial
class IndustrialConsumer(WaterConsumer):
    def __init__(self, cid, consumption, due, tariff):
        super().__init__(cid, consumption, due)
        self.tariff = tariff

    def compute_bill(self):
        return calculate(self.consumption, self.tariff)

# Slab Calculation
def calculate(units, slabs):
    bill = 0
    prev = 0

    for slab in slabs:
        limit = slab["upto"]
        rate = slab["rate"]

        if limit == "max":
            bill += (units - prev) * rate
            break

        if units > limit:
            bill += (limit - prev) * rate
            prev = limit
        else:
            bill += (units - prev) * rate
            break

    return bill

# Load Tariff
tariff = load_tariff()

today = datetime.today()

bill_file = open("bills_report.txt", "w")
summary = {"Residential":0,"Commercial":0,"Industrial":0}

with open("customers.csv","r") as file:
    reader = csv.DictReader(file)

    for row in reader:

        try:

            if row["Consumption"]=="":
                raise ValueError("Missing Consumption")

            if float(row["Consumption"])<0:
                raise NegativeConsumptionError

            ctype=row["Type"]

            if ctype=="Residential":
                obj=ResidentialConsumer(row["ID"],row["Consumption"],row["DueDate"],tariff[ctype])

            elif ctype=="Commercial":
                obj=CommercialConsumer(row["ID"],row["Consumption"],row["DueDate"],tariff[ctype])

            elif ctype=="Industrial":
                obj=IndustrialConsumer(row["ID"],row["Consumption"],row["DueDate"],tariff[ctype])

            else:
                raise InvalidCategoryError

            bill=obj.compute_bill()

            late=0
            due=datetime.strptime(row["DueDate"],"%Y-%m-%d")

            if today>due:
                late=bill*0.05

            total=bill+late

            summary[ctype]+=total

            bill_file.write(f"{row['ID']} {ctype} {row['Consumption']} kL Bill={bill:.2f} Late={late:.2f} Total={total:.2f}\n")

        except Exception as e:
            print("Error:",e)

bill_file.close()

with open("summary_report.txt","w") as f:
    for k,v in summary.items():
        f.write(f"{k} Revenue = {v:.2f}\n")

print("Reports Generated Successfully")