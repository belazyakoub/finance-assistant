# (title, area, reference, explanation, example, exercise, answer)
TOPICS = [
 ("Presentation of financial statements","IFRS / IAS","IAS 1; IFRS 18","IAS 1 sets the structure of statements. IFRS 18 replaces it for annual periods beginning on or after 1 January 2027.","Current and non-current items are shown separately.","A loan is due in 6 months. Current or non-current?","Current."),
 ("Inventories","IFRS / IAS","IAS 2","Measured at the lower of cost and net realisable value.","Cost 100, net realisable value 90: carry at 90.","Cost 50, net realisable value 65: carrying amount?","50."),
 ("Revenue from contracts","IFRS / IAS","IFRS 15","Revenue is recognised as performance obligations are satisfied, using a five-step model.","A one-year service paid up front is recognised over the year.","1,200 for 12 months of service: revenue after 3 months?","300."),
 ("Leases","IFRS / IAS","IFRS 16","Lessees recognise a right-of-use asset and lease liability, with short-term and low-value exemptions.","A 5-year office lease appears on the balance sheet.","Is a 6-month lease with no purchase option eligible for exemption?","Yes, as short-term."),
 ("Cash flow statement","Financial accounting","IAS 7","Cash flows are split into operating, investing and financing.","Buying equipment is investing.","Repaying loan principal is which activity?","Financing."),
 ("Public sector statements","IPSAS","IPSAS 1","Covers presentation of public-sector financial statements on the accrual basis; check the IPSASB site for successor standards.","A ministry reports assets and liabilities, not only cash.","Does accrual accounting record unpaid invoices?","Yes, as liabilities."),
 ("Double entry","Financial accounting","Conceptual basics","Every entry has equal debits and credits.","Credit sale: debit receivables, credit revenue.","Entry to pay a supplier by bank?","Debit payables, credit bank."),
 ("Break-even","Management accounting","Cost-volume-profit","Break-even units = fixed costs / (price - variable cost).","1,000 / (10 - 6) = 250 units.","Fixed 900, price 8, variable 5?","300 units."),
 ("Audit risk","Auditing","ISA 200; ISA 315","Audit risk combines the risk of material misstatement and detection risk.","Weak controls call for more substantive testing.","If assessed risk rises, should acceptable detection risk rise or fall?","Fall."),
 ("Current ratio","Financial analysis","Ratio analysis","Current assets / current liabilities; judge it against the industry.","400 / 200 = 2.0.","300 / 400?","0.75."),
 ("Net present value","Corporate finance","Discounted cash flow","Present value of inflows minus the investment.","110 next year at 10% is worth 100 today.","Invest 90 for that flow: NPV?","10."),
]


def search(query="", area=None):
    q = query.strip().lower()
    return [t for t in TOPICS if (area in (None, "All") or t[1] == area) and q in " ".join(t).lower()]
