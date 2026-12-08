# Automated extraction review

These labels were author-created and have not been independently human adjudicated. Exact-match scoring is deliberately strict.

## c1

Response: Acme reported revenue of 12 million euros in 2025, grew by 18%, and opened an office in Japan.

Expected: Acme reported revenue of 12 million euros in 2025; Acme grew by 18%; Acme opened an office in Japan
Extracted: Acme reported revenue of 12 million euros in 2025; Acme grew by 18%; Acme opened an office in Japan
Discrepancy: missed none; spurious none; offsets valid.

## c2

Response: Orion launched the Atlas product in 2023, and closed its Berlin office in 2024.

Expected: Orion launched the Atlas product in 2023; Orion closed its Berlin office in 2024
Extracted: Orion launched the Atlas product in 2023; Orion closed its Berlin office in 2024
Discrepancy: missed none; spurious none; offsets valid.

## c3

Response: Project Delta measured 40 participants in 2022, recruited 10 more in 2023, and published results in 2024.

Expected: Project Delta measured 40 participants in 2022; Project Delta recruited 10 more in 2023; Project Delta published results in 2024
Extracted: Project Delta measured 40 participants in 2022; Project Delta recruited 10 more in 2023; Project Delta published results in 2024
Discrepancy: missed none; spurious none; offsets valid.

## c4

Response: The device weighs 2 kg, uses a 5000 mAh battery, and launched in 2021.

Expected: The device weighs 2 kg; The device uses a 5000 mAh battery; The device launched in 2021
Extracted: The device weighs 2 kg; The device uses a 5000 mAh battery; The device launched in 2021
Discrepancy: missed none; spurious none; offsets valid.

## c5

Response: Hello. Acme increased revenue by 8% in 2025, and reduced costs by 3%.

Expected: Acme increased revenue by 8% in 2025; Acme reduced costs by 3%
Extracted: Acme increased revenue by 8% in 2025; Acme reduced costs by 3%
Discrepancy: missed none; spurious none; offsets valid.

## c6

Response: Helios reported revenue of 12 million euros and profit of 3 million euros in 2024.

Expected: Helios reported revenue of 12 million euros; Helios profit of 3 million euros in 2024
Extracted: Helios reported revenue of 12 million euros and profit of 3 million euros in 2024
Discrepancy: missed ['helios profit of 3 million euros in 2024', 'helios reported revenue of 12 million euros']; spurious ['helios reported revenue of 12 million euros and profit of 3 million euros in 2024']; offsets valid.

## c7

Response: The clinic recruited 40 patients in 2021 and published findings in 2023.

Expected: The clinic recruited 40 patients in 2021; The clinic published findings in 2023
Extracted: The clinic recruited 40 patients in 2021 and published findings in 2023
Discrepancy: missed ['the clinic published findings in 2023', 'the clinic recruited 40 patients in 2021']; spurious ['the clinic recruited 40 patients in 2021 and published findings in 2023']; offsets valid.

## c8

Response: The council did not approve the permit in 2022, and it closed the hearing in 2023.

Expected: The council did not approve the permit in 2022; The council closed the hearing in 2023
Extracted: The council did not approve the permit in 2022; The council did not approve the permit in 2022, and it it closed the hearing in 2023
Discrepancy: missed ['the council closed the hearing in 2023']; spurious ['the council did not approve the permit in 2022, and it it closed the hearing in 2023']; offsets valid.

## c9

Response: Atlas measured 50 kg in March 2024, then reported 45 kg in April 2024.

Expected: Atlas measured 50 kg in March 2024; Atlas reported 45 kg in April 2024
Extracted: Atlas measured 50 kg in March 2024; Atlas then reported 45 kg in April 2024
Discrepancy: missed ['atlas reported 45 kg in april 2024']; spurious ['atlas then reported 45 kg in april 2024']; offsets valid.

## c10

Response: The laboratory reported 18 samples in 2020, 21 samples in 2021, and 23 samples in 2022.

Expected: The laboratory reported 18 samples in 2020; The laboratory 21 samples in 2021; The laboratory 23 samples in 2022
Extracted: The laboratory reported 18 samples in 2020; The laboratory 21 samples in 2021; The laboratory 23 samples in 2022
Discrepancy: missed none; spurious none; offsets valid.

## c11

Response: Orion opened a Berlin office, but the company did not open a Rome office.

Expected: Orion opened a Berlin office; Orion did not open a Rome office
Extracted: Orion opened a Berlin office; Orion but the company did not open a Rome office
Discrepancy: missed ['orion did not open a rome office']; spurious ['orion but the company did not open a rome office']; offsets valid.

## c12

Response: The device uses 8 GB memory and weighs 2 kg.

Expected: The device uses 8 GB memory; The device weighs 2 kg
Extracted: The device uses 8 GB memory and weighs 2 kg
Discrepancy: missed ['the device uses 8 gb memory', 'the device weighs 2 kg']; spurious ['the device uses 8 gb memory and weighs 2 kg']; offsets valid.

## c13

Response: In 2025, Project Vega reported 12 failures, while Project Nova reported 4 failures.

Expected: In 2025, Project Vega reported 12 failures; Project Nova reported 4 failures
Extracted: Project Vega reported 12 failures; In 2025, Project Vega while Project Nova reported 4 failures
Discrepancy: missed ['in 2025, project vega reported 12 failures', 'project nova reported 4 failures']; spurious ['in 2025, project vega while project nova reported 4 failures', 'project vega reported 12 failures']; offsets valid.

## c14

Response: Aster published the report in 2019. It revised the report in 2021.

Expected: Aster published the report in 2019; It revised the report in 2021
Extracted: Aster published the report in 2019; It revised the report in 2021
Discrepancy: missed none; spurious none; offsets valid.

## c15

Response: The regulator approved the product only for adults in 2024.

Expected: The regulator approved the product only for adults in 2024
Extracted: The regulator approved the product only for adults in 2024
Discrepancy: missed none; spurious none; offsets valid.

## c16

Response: The system processed 70 requests per second but dropped 5 requests per second during the test.

Expected: The system processed 70 requests per second; The system dropped 5 requests per second during the test
Extracted: The system processed 70 requests per second but dropped 5 requests per second during the test
Discrepancy: missed ['the system dropped 5 requests per second during the test', 'the system processed 70 requests per second']; spurious ['the system processed 70 requests per second but dropped 5 requests per second during the test']; offsets valid.

## c17

Response: According to [source:annual], Acme reported revenue of 9 million euros in 2025 and opened a Paris office.

Expected: According to [source:annual], Acme reported revenue of 9 million euros in 2025; Acme opened a Paris office
Extracted: According to; Acme reported revenue of 9 million euros in 2025; According to , Acme opened a Paris office
Discrepancy: missed ['according to [source:annual], acme reported revenue of 9 million euros in 2025', 'acme opened a paris office']; spurious ['according to', 'according to , acme opened a paris office', 'acme reported revenue of 9 million euros in 2025']; offsets valid.

## c18

Response: The trial included 120 volunteers; 15 withdrew before the final visit.

Expected: The trial included 120 volunteers; 15 withdrew before the final visit
Extracted: The trial included 120 volunteers; 15 withdrew before the final visit
Discrepancy: missed ['15 withdrew before the final visit', 'the trial included 120 volunteers']; spurious ['the trial included 120 volunteers; 15 withdrew before the final visit']; offsets valid.

## c19

Response: The spacecraft launched in 2020, although its instrument began recording data in 2021.

Expected: The spacecraft launched in 2020; its instrument began recording data in 2021
Extracted: The spacecraft launched in 2020; The spacecraft although its instrument began recording data in 2021
Discrepancy: missed ['its instrument began recording data in 2021']; spurious ['the spacecraft although its instrument began recording data in 2021']; offsets valid.

## c20

Response: Perhaps the result is promising. Beacon increased output by 7% in 2023.

Expected: Beacon increased output by 7% in 2023
Extracted: Beacon increased output by 7% in 2023
Discrepancy: missed none; spurious none; offsets valid.
