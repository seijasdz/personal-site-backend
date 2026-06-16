class BackgroundJobNotFoundError(LookupError):
    def __init__(self, job_name: str) -> None:
        super().__init__(f"Background job '{job_name}' is not registered.")
        self.job_name = job_name


class BackgroundJobAlreadyRegisteredError(ValueError):
    def __init__(self, job_name: str) -> None:
        super().__init__(f"Background job '{job_name}' is already registered.")
        self.job_name = job_name
