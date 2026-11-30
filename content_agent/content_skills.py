from pathlib import Path
from deepagents.backends.filesystem import FilesystemBackend
from deepagents.middleware import SkillsMiddleware
from content_tools import CONTENT_TOOLS


BASE_DIR = Path(__file__).resolve().parent


def create_skills_middleware(backend):

    skills_middleware = SkillsMiddleware(
        backend=backend,

        sources=[
            "/skills/"
        ],

        tools= CONTENT_TOOLS
    )

    return skills_middleware
