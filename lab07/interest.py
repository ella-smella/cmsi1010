def investment_value(start, interest_rate, tax_rate, deposit, years, compounds=1):
    """Deposit is added once per year (at year end); interest compounds `compounds` times per year."""
    balance = start
    periodic_rate = interest_rate / compounds
    for _ in range(years):
        for _ in range(compounds):
            interest_earned = balance * periodic_rate
            taxes = interest_earned * tax_rate
            balance += interest_earned - taxes
        balance += deposit
    return balance

def years_to_reach_goal(start, interest_rate, tax_rate, deposit, goal, compounds=1):
    balance = start
    years = 0
    periodic_rate = interest_rate / compounds
    while balance < goal:
        growth_possible = balance * periodic_rate * (1 - tax_rate) > 0 or deposit > 0
        if not growth_possible:
            raise ValueError("Goal can never be reached with these parameters.")
        for _ in range(compounds):
            interest_earned = balance * periodic_rate
            taxes = interest_earned * tax_rate
            balance += interest_earned - taxes
        balance += deposit
        years += 1
    return years

print(investment_value(start=1000, interest_rate=0.05, tax_rate=0, deposit=0, years=10))  
print(investment_value(start=1000, interest_rate=0.05, tax_rate=0, deposit=100, years=10)) 
print(investment_value(start=10000, interest_rate=0.13, tax_rate=0.25, deposit=1000, years=30))  
print(investment_value(start=1, interest_rate=1, tax_rate=0, deposit=0, years=20)) 

print(years_to_reach_goal(start=100, interest_rate=0.03, tax_rate=0.14, deposit=400, goal=2000))
print(years_to_reach_goal(start=0, interest_rate=0.03, tax_rate=0.14, deposit=100, goal=2000))

print(investment_value(start=1000, interest_rate=0.05, tax_rate=0, deposit=0, years=10, compounds=12))
print(years_to_reach_goal(start=100, interest_rate=0.03, tax_rate=0.14, deposit=400, goal=2000, compounds=4))