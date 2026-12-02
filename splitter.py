def simplify_settlements(net_balances: dict[str, float]) -> list[tuple[str, str, float]]:
    debtors = [[person, -bal] for person, bal in net_balances.items() if bal < -0.5]
    creditors = [[person, bal] for person, bal in net_balances.items() if bal > 0.5]
    debtors.sort(key=lambda x: x[1], reverse=True)
    creditors.sort(key=lambda x: x[1], reverse=True)

    transfers = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        d_name, d_amt = debtors[i]
        c_name, c_amt = creditors[j]
        pay = round(min(d_amt, c_amt), 0)
        if pay > 0:
            transfers.append((d_name, c_name, pay))
        debtors[i][1] -= pay
        creditors[j][1] -= pay
        if debtors[i][1] <= 0.5:
            i += 1
        if creditors[j][1] <= 0.5:
            j += 1
    return transfers