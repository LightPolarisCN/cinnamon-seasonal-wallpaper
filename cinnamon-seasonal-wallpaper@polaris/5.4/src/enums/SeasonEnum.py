class SeasonEnum:
    SPRING = "spring"
    SUMMER = "summer"
    AUTUMN = "autumn"
    WINTER = "winter"

    ALL = (SPRING, SUMMER, AUTUMN, WINTER)

    LABELS = {
        SPRING: "Spring",
        SUMMER: "Summer",
        AUTUMN: "Autumn",
        WINTER: "Winter",
    }

    DEFAULT_IMAGE_SET = {
        SPRING: "lakeside",
        SUMMER: "island",
        AUTUMN: "mountains",
        WINTER: "aurora",
    }


class SeasonCalendarEnum:
    METEOROLOGICAL = "meteorological"
    ASTRONOMICAL = "astronomical"
    CUSTOM = "custom"


class HemisphereEnum:
    NORTH = "north"
    SOUTH = "south"
    AUTO = "auto"
