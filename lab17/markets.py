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