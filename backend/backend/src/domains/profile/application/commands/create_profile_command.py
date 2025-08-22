"""Create profile command."""

from dataclasses import dataclass
from ....shared.application.base_command import BaseCommand
from ..dtos.profile_dto import PersonalInfoDto


@dataclass
class CreateProfileCommand(BaseCommand):
    """Command to create a new profile."""
    
    user_id: str
    personal_info: PersonalInfoDto