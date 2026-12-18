# RemoteOK Jobs Scraper JSON schema explorer

Why did a search for Python return a data analyst? The [RemoteOK Jobs Scraper on Apify](https://apify.com/benthepythondev/remoteok-jobs-scraper) checks descriptions as well as titles, employers, locations and tags. This offline tool shows which field matched and builds a request for your filters.

**[Download the explorer](https://github.com/benthepythondev00/remoteok-jobs-explorer/raw/refs/heads/main/index.html)** and open the saved HTML in a browser. If your browser displays the source, save it as `index.html`. The file includes its font, code and five fictional jobs. It makes no requests and takes no credentials.

![Job filters beside the generated JSON, with matching words highlighted in three jobs](explorer.png)

## Try a search

1. Start with `python` as the keyword. Three samples match. The analyst mentions Python only in the description.
2. Enter `python` in Tag. The analyst disappears because the tags are data and SQL.
3. Enter `UK` in Location. Select the backend developer and inspect `search` in Job JSON. Clear the filters to see all five jobs.

The Actor looks for case-insensitive substrings in the original feed before it removes markup. The preview uses clean sample text. It explains matching behavior without predicting today’s job count.

## Use the API with Python or curl

Python 3.11 or later needs no packages. Download the Python example from the explorer or use [jobs.py](examples/jobs.py) from this repository. From the repository root, preview the request and check the public input fields without a token or a paid run.

```sh
python examples/jobs.py
python examples/jobs.py --schema
```

For a paid run, set `APIFY_TOKEN` in your local environment using [Apify’s authentication instructions](https://docs.apify.com/api/v2#authentication). Choose **one** of these commands. Each starts a separate run.

```sh
python examples/jobs.py --run > results.json
```

```sh
sh examples/jobs.sh > results.json
```

The Python example records the first nonempty response in `.remoteok-first-result.json` in the current directory. The file holds just the event name and row count. Nothing is reported back to this project. A timeout can leave a run in progress. Check Apify Console before retrying.

## Which schema should I use?

| File | Meaning |
| --- | --- |
| [Input](schema/input.json) | Four fields from build 1.0.3. The schema default for maxResults is 50, the form prefill is 10 and the example requests 5. The accepted range is 1 to 500. |
| [Output](schema/output.json) | The link to the dataset items, separate from the shape of each job. |
| [Dataset](schema/dataset.json) | The published overview lists title, URL, source and scraped_at. |
| [Sample row](schema/row.json) | A 15-field model inferred from the Actor code and checked locally with real feed records. Use posted_at for the source date. |

The [build snapshot](schema/snapshot.json) identifies the [published API definition](https://api.apify.com/v2/acts/benthepythondev~remoteok-jobs-scraper/builds/default/openapi.json). The examples are fictional. To rebuild the HTML and run the offline tests, use `python build.py` and `python -m unittest discover -s tests`.

## Questions

**What does a job contain?** A job includes the source ID, role, employer, location, tags, salary fields, posting date, description, links and search context. For hiring dashboards, retain the original [Remote OK](https://remoteok.com/api) listing URL and credit Remote OK with a direct follow link when showing its data. No endorsement is implied.

**Does zero mean unpaid?** A pair of zero bounds can indicate missing pay. Exclude those rows from pay averages. If currency is missing, keep the amounts separate from known currencies.

**How much does a run cost?** The explorer is free. On December 18, 2026, the [Actor pricing page](https://apify.com/benthepythondev/remoteok-jobs-scraper/pricing) listed Free plan rates of $0.003 per result and $0.00005 per start event. At the default 512 MB, five results and one start cost $0.01505. The generated Python and curl requests set that charge limit for five rows and adjust it with maxResults. JSON alone carries no spending limit.

Code is MIT licensed. IBM Plex Sans is distributed under the [SIL Open Font License](OFL.txt). The included schemas describe the linked Actor.
