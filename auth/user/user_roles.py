import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"

    #Role hierarchy lowest -> highest
    __order = ["user", "moderator", "admin"]

    def __lt__(self, other: "UserRole | str") -> bool:
        other_value : str = other.value if isinstance(other, UserRole) else other
        return self.__order.index(self.value) < self.__order.index(other_value)
    
    def __le__(self, other: "UserRole | str") -> bool:
        other_value : str = other.value if isinstance(other, UserRole) else other
        return self.__order.index(self.value) <= self.__order.index(other_value)
    
    def __gt__(self, other: "UserRole | str") -> bool:
        other_value : str = other.value if isinstance(other, UserRole) else other
        return self.__order.index(self.value) > self.__order.index(other_value)
    
    def __ge__(self, other: "UserRole | str") -> bool:
        other_value : str = other.value if isinstance(other, UserRole) else other
        return self.__order.index(self.value) >= self.__order.index(other_value)
        
    def __eq__(self, other: object) -> bool:
        if isinstance(other, UserRole):
            return self.value == other.value
        elif isinstance(other, str):
            return self.value == other
        return False
    
    def __hash__(self) -> int:
        return hash(self.value)