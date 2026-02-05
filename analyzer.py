import json

import requests
import time
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logging.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# Exercise 1
# response = requests.get(url="https://jsonplaceholder.typicode.com/posts/1")
# data = response.json()

# print(response.status_code)
# print(data["title"])
# print(data["body"])


# Exercise 2
# response = requests.get(url="https://jsonplaceholder.typicode.com/posts", params={"userID": 1})
# data = response.json()
# print(len(data))


# Exercise 3
# response = requests.get("https://jsonplaceholder.typicode.com/posts/99999")
# if response.status_code == 200:
#     print("Success!")
#     data = response.json()
# else:
#     print(f"Error: {response.status_code}")


# try:
#     response = requests.get("https://jsonplaceholder.typicode.com/posts/99999")
#     response.raise_for_status()
#     data = response.json()
# except requests.exceptions.HTTPError as e:
#     print(f"HTTP Error: {e}")


# I would say method 2 is more comprehensive and you use the requests library to raise the error.


def fetch_repo_data(owner, repo):
    """
    Fetch repository information from GitHub API
    API endpoint: https://api.github.com/repos/{owner}/{repo}

    Returns:
        dict with repo data if successful, None if error
    """
    url = f"https://api.github.com/repos/{owner}/{repo}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        time.sleep(5)
        data = response.json()
        logging.info(f"Success!")

        return data

    except requests.exceptions.HTTPError as h:
        logging.error(f"HTTP error: {h}")
        raise
    except requests.exceptions.ConnectionError as c:
        logging.error(f"Connection error: {c}")
        raise
    except requests.exceptions.Timeout as t:
        logging.error(f"Timeout error: {t}")
        raise
    except requests.exceptions.RequestException as e:
        logging.error(f"Other error occurred: {e}")
        raise


vlad = fetch_repo_data("tensorflow", "tensorflow")
print(vlad)


def parse_repo_data(repo_json):
    """
    Extract relevant info from GitHub API response.

    Args:
        repo_json (dict): Data extracted from the API

    Returns:
        cleaned_data (dict): Dict with relevant features
    """
    cleaned_data = {
        "name": repo_json["name"],
        "full_name": repo_json["full_name"],
        "description": repo_json["description"],
        "stars": repo_json["stargazers_count"],
        "forks": repo_json["forks_count"],
        "open_issues": repo_json["open_issues_count"],
        "language": repo_json["language"],
        "created_at": repo_json["created_at"],
        "updated_at": repo_json["updated_at"],
        "url": repo_json["html_url"]
    }
    for key, value in cleaned_data.items():
        if value is None:
            cleaned_data.get(key, "None")

    return cleaned_data


#print(parse_repo_data(vlad))


def fetch_language(owner, repo):
    """
    Fetch programming language breakdown for a repo.

    Args:
        owner (string):
        repo (string):

    Returns:
        language_data (dict): Dict with language percentages, None if error
    """

    url = f"https://api.github.com/repos/{owner}/{repo}/languages"

    try:
        response = requests.get(url)
        response.raise_for_status()
        time.sleep(5)
        languages = response.json()
        logging.info(f"Success in retrieving repo languages!")

        total_bytes = sum(languages.values())
        language_data = {name: round((bt / total_bytes) * 100, 2) for name, bt in languages.items()}

        return language_data

    except requests.exceptions.HTTPError as h:
        logging.error(f"HTTP error: {h}")
        raise
    except requests.exceptions.ConnectionError as c:
        logging.error(f"Connection error: {c}")
        raise
    except requests.exceptions.Timeout as t:
        logging.error(f"Timeout error: {t}")
        raise
    except requests.exceptions.RequestException as e:
        logging.error(f"Other error occurred: {e}")
        raise




from collections import Counter


def analyze_repositories(repo_data_list):

    most_starred = max(repo_data_list, key=lambda x: x["stars"])
    most_forked = max(repo_data_list, key= lambda x: x["forks"])

    analysis_data = {
        "most_starred": {
            "name": most_starred["name"],
            "full_name": most_starred["full_name"],
            "stars": most_starred["stars"]
        },
        "most_forked": {
            "name": most_forked["name"],
            "full_name": most_forked["full_name"],
            "stars": most_forked["forks"]
        },
        "average_stars": sum(element["stars"] for element in repo_data_list) / len(repo_data_list),
        "total_stars": sum(element["stars"] for element in repo_data_list),
        "most_common_language": Counter(language["language"] for language in repo_data_list).most_common(1)

    }
    return analysis_data


def generate_report(filename="github_analysis.json"):

    with open("config.json", "r") as f:
        config = json.load(f)

    all_repos = []

    for repo in config["repositories"]:
        get_data = fetch_repo_data(repo["owner"], repo["repo"])
        parsed_data = parse_repo_data(get_data)
        languages_data = fetch_language(repo["owner"], repo["repo"])

        parsed_data["languages"] = languages_data
        all_repos.append(parsed_data)

    analysis = analyze_repositories(all_repos)

    output = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_repositories": len(all_repos),
        "analysis": analysis,
        "repositories": all_repos
    }

    with open(filename, "w") as f:
        json.dump(output, f, indent=2)




