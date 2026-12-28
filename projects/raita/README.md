# Raita · ರೈತ ಮಿತ್ರ

[Ask a question in Kannada or English](https://chandannarayanappa.github.io/farmers/#raita)

A farmer asking about tomato prices and rain can get both the market report and the district bulletin in one response. An unfamiliar request prompts a choice of topics. The tool never estimates a price, diagnoses a crop or recommends a chemical.

## Run the LangGraph workflow

From this directory, with Python 3.12 in a virtual environment:

    python -m pip install -r requirements.txt
    python agent.py "ನಾಳೆ ಮಳೆ ಬರಬಹುದೇ?"
    python -m unittest -v

For English output use agent.invoke({"question": "tomato price", "english": True}) from Python after importing agent from agent.py.

The retrieval node compares curated phrases and character trigrams. A conditional edge selects a local source lookup or clarification. The matcher can miss dialects and typos or return an irrelevant link. The 15 synthetic examples cover multiple intents, unknown questions and transliteration. They are regression tests, not field accuracy measurements.

The browser implements the same retrieval rules locally in JavaScript. It sends no question to a hosted agent. External links require connectivity. Keep resources.json and site/farmers/resources.js synchronized when refreshing sources.

## Source directory

- [ReMS market reports](https://www.remsl.in/wordpress/reports/)
- [IMD local-language district bulletins](https://mausam.imd.gov.in/responsive/agromet_adv_ser_district_current_lo.php)
- [Kisan Call Centre language coverage](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2201003&lang=1&reg=6) and [telephone number](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=112316)

Independent prototype. No government affiliation. Check publication dates and district availability at the source.
