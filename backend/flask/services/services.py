from ..repository import Repository

class Services:
    def __init__(self, repo: Repository):
        self.repo: Repository = repo

        