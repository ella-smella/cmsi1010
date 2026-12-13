import csv
from collections import Counter
import matplotlib.pyplot as plt

with open('farmers_markets.csv', 'r') as file:
    markets = [row for row in csv.DictReader(file)]

def market_names_in_state(state):
    return [m['MarketName'] for m in markets if m['State'] == state]


def markets_selling_nuts():
    return [m for m in markets if m['Nuts'] == 'Y']


def markets_in_maine_selling_nuts_but_not_seafood():
    return [
        m
        for m in markets
        if m['State'] == 'Maine' and m['Nuts'] == 'Y' and m['Seafood'] == 'N'
    ]


def markets_with_you_tube_west_of_100():
    return [
        (m['MarketName'], m['street'], m['city'], m['zip'])
        for m in markets
        if float(m['x']) < -100 and m['Youtube'] != ''
    ]


def market_counts_by_state():
    return dict(Counter(m['State'] for m in markets))

def cities_with_multiple_markets():
    counts = Counter(
        (m['city'], m['State']) for m in markets if m['city'].strip() != ''
    )
    return {place: n for place, n in counts.items() if n > 1}


def state_with_most_markets():
    return max(market_counts_by_state().items(), key=lambda item: item[1])


def average_markets_per_state():
    counts = market_counts_by_state()
    return sum(counts.values()) / len(counts)


def state_with_highest_snap_percentage():
    totals = Counter(m['State'] for m in markets)
    snap = Counter(m['State'] for m in markets if m['SNAP'] == 'Y')
    percentages = {state: 100 * snap[state] / totals[state] for state in totals}
    return max(percentages.items(), key=lambda item: item[1])


def plot_market_histogram():
    state_counts = market_counts_by_state()
    plt.bar(state_counts.keys(), state_counts.values())
    plt.xticks(rotation=90)
    plt.xlabel('State')
    plt.ylabel('Number of Farmers Markets')
    plt.title('Farmers Markets by State')
    plt.tight_layout()
    plt.show()

print(plot_market_histogram())