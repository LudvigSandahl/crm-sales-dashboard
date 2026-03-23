from flask import Flask, render_template
import requests
import pdb
from datetime import datetime, timedelta

"""
If you want to debug your app, one of the ways you can do that is to use:
import pdb; pdb.set_trace()
Add that line of code anywhere, and it will act as a breakpoint and halt
your application
"""

app = Flask(__name__, static_url_path="/static")

# Paste the API-key you have received as the value for "x-api-key"
headers = {
    "Content-Type": "application/json",
    "Accept": "application/hal+json",
    "x-api-key": "YOUR_API_KEY_HERE",
}


# Index page
@app.route("/")
def index():
    return render_template("home.html")


def get_won_deals():
    current_year = datetime.now().year - 1
    min_date = f"{current_year}-01-01"
    max_date = f"{current_year}-12-31"
    

    base_url = "https://appercase-testing.lime-crm.com/appercase/api/v1/"
    endpoint = "limeobject/deal/"
    params = f"dealstatus=agreement&min-closeddate={min_date}&max-closeddate={max_date}"
    url = f"{base_url}{endpoint}?{params}"
    response_deals = get_api_data(headers=headers, url=url)
    return response_deals

def get_won_deals_per_customer():
    current_year = datetime.now().year-1
    min_date = f"{current_year}-01-01"
    max_date = f"{current_year}-12-31"

    base_url = "https://appercase-testing.lime-crm.com/appercase/api/v1/"
    endpoint = "limeobject/deal/"
    params = f"dealstatus=agreement&min-closeddate={min_date}&max-closeddate={max_date}&_embed=company"
    url = f"{base_url}{endpoint}?{params}"
    response_deals = get_api_data(headers=headers, url=url)
    return response_deals


def get_all_companies():
    base_url = "https://appercase-testing.lime-crm.com/appercase/api/v1/"
    endpoint = "limeobject/company/"
    url = f"{base_url}{endpoint}"
    companies = get_api_data(headers=headers, url=url)
    return companies


def get_all_won_deals():
    base_url = "https://appercase-testing.lime-crm.com/appercase/api/v1/"
    endpoint = "limeobject/deal/"
    params = f"dealstatus=agreement"
    url = f"{base_url}{endpoint}?{params}"
    deals = get_api_data(headers=headers, url=url)
    return deals



@app.route("/assignment1")
def assignment1():
    """
    Calculate and present the average deal value for won deals the last year.
    """
    response_deals = get_won_deals()

    total = 0
    for deal in response_deals:
        total += deal["value"]

    if len(response_deals) > 0:
        count = len(response_deals)
        average = f"{int(total / len(response_deals)):,}".replace(",", " ")
        total_formatted = f"{int(total):,}".replace(",", " ")
        return render_template("assignment1.html", average=average, total=total_formatted,count=count)
        
    else:
        msg = "No deals found"
        return render_template("assignment1.html", msg=msg)


@app.route("/assignment2")
def assignment2():

    response_deals = get_won_deals()
    deals_per_month = {}
    for deal in response_deals:
        closed_date = deal["closeddate"]
        if closed_date is None:
            continue      
        # Plocka ut månad (position 5-6) från datumsträngen "YYYY-MM-DD...
        month = closed_date[5:7]
        #Om månaden redan finns i dict, öka antal med 1, annars sätt den till 1
        if month in deals_per_month:
            deals_per_month[month] += 1
        else:
            deals_per_month[month] = 1

    # Säkerställ att alla 12 månader finns, fyll i "0" för månader utan deals
    all_months = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
    for m in all_months:
        if m not in deals_per_month:
            deals_per_month[m] = 0

    # Sortera månadsordningen korrekt (01, 02, 03...)
    deals_per_month = dict(sorted(deals_per_month.items()))
    
    # Ordbok för att omvandla månadsnummer till månadsnamn
    month_names = {
    "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
    "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
    "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"
    }

    # Omvandla dictionary till två listor för Chart.js
    # months = ["Jan", "Feb"...] och counts = [1, 1, 2...]
    months = [month_names[m] for m in deals_per_month.keys()]
    counts = list(deals_per_month.values())

    return render_template("assignment2.html", months=months, counts=counts)


@app.route("/assignment3")
def assignment3():

    response_deals = get_won_deals_per_customer()

    value_per_customer = {}
    for deal in response_deals:
        embedded = deal["_embedded"]            # nivå 1 — hämta embedded-objektet
        company = embedded["relation_company"]  # nivå 2 — hämta företagsobjektet
        company_name = company["name"]          # nivå 3 — hämta företagsnamnet
        value = deal["value"]



        if company_name in value_per_customer:
            value_per_customer[company_name] += value
        else:
            value_per_customer[company_name] = value
    
    #Sortera efter värde, högst först
    customers_sorted = sorted(value_per_customer.items(), key=lambda x: x[1], reverse=True)
    #omvandla sorterade listan tillbaka till dictionary
    value_per_customer = dict(customers_sorted)

    # Omvandla till listor för Chart.js (diagrammet)
    customers = list(value_per_customer.keys())
    values = list(value_per_customer.values())
    
    # Skicka både listor (för diagram) och dictionary (för tabell) till HTML
    return render_template("assignment3.html", customers=customers, values=values, value_per_customer=value_per_customer)


@app.route("/assignment4")
def assignment4():
    """
    Calculate company buyingstatus based on the following rules, and present all
    companies and their new status (you do not have to update this status in Lime):

        - A company which has bought anything the past year should have buyingstatus
         “active”.
        - A company which has never bought anything should be considered a “prospect”
         unless it has the status “notinterested”.
        - A company which has bought something in the past, but not the last year
         should have the buyingstatus “excustomer”.

    """
    companies = get_all_companies()
    won_deals = get_all_won_deals()
    one_year_ago = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")

    company_status = []
    for company in companies:
        company_name = company["name"]
        company_id = company["_id"]
        buying_status = company["buyingstatus"]["key"]

        company_deals = []
        for d in won_deals:
            if d["company"] == company_id:
                company_deals.append(d)

        has_recent_deal = False
        for d in company_deals:
            if d["closeddate"] and d["closeddate"] > one_year_ago:
                has_recent_deal = True
        if has_recent_deal:
            status = "active"
        elif len(company_deals) == 0 and buying_status == "notinterested":
            status = "notinterested"
        elif len(company_deals) == 0:
            status = "prospect"
        else:
            status = "excustomer"
        
        
        # Hitta senaste deal-datum för att visa historik i tabellen för last deal made
        latest_deal_date = None
        for d in company_deals:
            if d["closeddate"]:
                if latest_deal_date is None or d["closeddate"] > latest_deal_date:
                    latest_deal_date = d["closeddate"][:10] # Plocka ut "YYYY-MM-DD" delen

        company_status.append({
            "name": company_name, 
            "status": status,
            "latest_deal_date": latest_deal_date if latest_deal_date else "N/A"
        })
       
    # Räkna antal företag per status, för cirekldiagramet i HTML
    status_counts = {"active": 0, "prospect": 0, "excustomer": 0, "notinterested": 0}
    for c in company_status:
        status_counts[c["status"]] += 1

    # Omvandla till listor för Chart.js
    status_labels = list(status_counts.keys())
    status_values = list(status_counts.values())

    return render_template("assignment4.html", company_status=company_status, status_labels=status_labels, status_values=status_values)






# Example of function for REST API call to get data from Lime
def get_api_data(headers: dict, url: str) -> list:
    # Call to get first data page from the API
    res = requests.get(url=url, headers=headers)

    # Get limeobjects
    limeobjects = res.json().get("_embedded").get("limeobjects")

    # Check for more data pages and get thoose too
    nextpage = res.json().get("_links").get("next")
    while nextpage is not None:
        url = nextpage["href"]
        res = requests.get(url=url, headers=headers)

        limeobjects += res.json().get("_embedded").get("limeobjects")
        nextpage = res.json().get("_links").get("next")

    return limeobjects


if __name__ == "__main__":
    app.secret_key = "somethingsecret"
    app.run(debug=True)
