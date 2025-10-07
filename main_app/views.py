import requests
from datetime import datetime, timedelta
from django.shortcuts import render
import json
from xml.etree import ElementTree as ET


def index(request):
    end_date = datetime.today()
    start_date = end_date - timedelta(days=30)

    date_req1 = start_date.strftime("%d/%m/%Y")
    date_req2 = end_date.strftime("%d/%m/%Y")

    currency_codes = {
        'USD': 'R01235',
        'EUR': 'R01239',
        'CNY': 'R01375'
    }

    all_data = {}

    for name, code in currency_codes.items():
        try:
            url = "http://www.cbr.ru/scripts/XML_dynamic.asp"
            params = {
                'date_req1': date_req1,
                'date_req2': date_req2,
                'VAL_NM_RQ': code
            }

            response = requests.get(url, params=params)
            response.raise_for_status()

            root = ET.fromstring(response.content)

            currency_data = []
            for record in root.findall('Record'):
                date = record.get('Date')
                nominal = int(record.find('Nominal').text)
                value = float(record.find('Value').text.replace(',', '.'))

                rate_per_unit = value / nominal

                currency_data.append({
                    'date': date,
                    'value': round(rate_per_unit, 4)
                })

            all_data[name] = currency_data

        except Exception as e:
            print(f"Ошибка при загрузке {name}: {e}")
            all_data[name] = []

    context = {
        'currency_data_json': json.dumps(all_data, ensure_ascii=False)
    }
    return render(request, 'main_app/index.html', context)