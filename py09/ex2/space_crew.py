#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   space_crew.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/05 13:44:23 by aantela-            #+#    #+#            #
#   Updated: 2026/12/05 13:44:24 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from pydantic import (BaseModel,            # type: ignore[import-not-found]
                      Field, model_validator,
                      ValidationError)
from enum import Enum
from typing import Any
from datetime import datetime


class Rank(str, Enum):
    CADET = "Cadet"
    OFFICER = "Officer"
    LIEUTENANT = "Lieutenant"
    CAPTAIN = "Captain"
    COMMANDER = "Commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank  # Enum
    age: int = Field(ge=18, le=80)  # ge=great our equal le=less our equal
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = Field(default=True)


class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = Field(default="planned")
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def mission_validation_rules(self: Any) -> Any:
        if not self.mission_id.startswith("M"):
            raise ValueError(
                "Mission ID must Start with 'M'")
        if not any(
            member.rank in (Rank.CAPTAIN, Rank.COMMANDER)
            for member in self.crew
        ):
            raise ValueError(
                "Must have at least one Commander or Captain"
            )
        if self.duration_days > 365:
            experienced_count = sum(
                member.years_experience > 5
                for member in self.crew
            )
            if experienced_count * 2 < len(self.crew):
                raise ValueError(
                    "Long mission (> 365 days) needs at least 50% experienced "
                    "crew (more than 5 years)"
                )
        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")

        return self


def print_mission(mission: SpaceMission) -> None:
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for member in mission.crew:
        print(
            f"- {member.name} ({member.rank.value.lower()})"
            f" - {member.specialization}"
        )


def main() -> None:
    print("Space Mission Crew Validation")
    print("=========================================")
    print("Valid mission created:")

    try:
        crew = [
            CrewMember(
                member_id="C001",
                name="Sarah Connor",
                rank=Rank.COMMANDER,
                age=42,
                specialization="Mission Command",
                years_experience=15,
            ),
            CrewMember(
                member_id="C002",
                name="John Smith",
                rank=Rank.LIEUTENANT,
                age=35,
                specialization="Navigation",
                years_experience=10,
            ),
            CrewMember(
                member_id="C003",
                name="Alice Johnson",
                rank=Rank.OFFICER,
                age=31,
                specialization="Engineering",
                years_experience=8,
            ),
        ]

        mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime.now(),
            duration_days=900,
            crew=crew,
            budget_millions=2500.0,
        )
        print_mission(mission)

        print("=========================================")
        print("Expected validation error:")

        invalid_crew = [
            CrewMember(
                member_id="C004",
                name="Pilot One",
                rank=Rank.LIEUTENANT,
                age=34,
                specialization="Navigation",
                years_experience=10,
            ),
            CrewMember(
                member_id="C005",
                name="Pilot Two",
                rank=Rank.OFFICER,
                age=29,
                specialization="Engineering",
                years_experience=7,
            ),
        ]

        SpaceMission(
            mission_id="M2024_TEST",
            mission_name="Invalid Mission",
            destination="Moon",
            launch_date=datetime.now(),
            duration_days=30,
            crew=invalid_crew,
            budget_millions=100.0,
        )
    except ValidationError as e:
        message = e.errors()[0]["msg"]
        print(message.removeprefix("Value error, "))


if __name__ == "__main__":
    main()
