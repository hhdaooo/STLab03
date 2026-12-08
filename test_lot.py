import pytest
from datetime import datetime

from parking_app import ParkingLot

# UNIT TEST CHO LỚP PARKINGLOT CÓ STATE


class ParkingLotCase:
    def setup_method(self):
        """Tạo state mới cho từng test"""
        self.lot = ParkingLot(capacity=3)
        self.time_in = datetime.strptime("09:00", "%H:%M")
        self.time_out = datetime.strptime("11:00", "%H:%M")
        self.plate = "59B-16469"

    def add_vehicle_inside(
        self,
        plate="59B-16469",
        vehicle="MOTORBIKE",
        time_in=None,
    ):
        """Chuẩn bị một xe đang ở trong bãi cho các test check-out."""
        if time_in is None:
            time_in = self.time_in
        self.lot.inside[plate] = (vehicle, time_in)
        self.lot.occupied += 1


# REQ-06
class TestReq06CanEnter(ParkingLotCase):
    def test_positive_can_enter_conditions(self):
        self.lot.debts["59B-16469"] = 0
        assert self.lot.can_enter("59B-16469") is True

    @pytest.mark.parametrize(
        "plate, blacklisted, debt, expected",
        [
            ("59B-16469", False, 99_999, True),   # edge: dưới giới hạn nợ
            ("59B-16469", False, 100_000, False), # edge: đúng giới hạn nợ
        ],
    )
    def test_edge_can_enter_conditions(self, plate, blacklisted, debt, expected):
        if blacklisted:
            self.lot.blacklist.add(plate)
        self.lot.debts[plate] = debt

        assert self.lot.can_enter(plate) is expected

    @pytest.mark.parametrize(
        "plate, blacklisted, debt, expected",
        [
            ("59b-16469", False, 0, False),       # negative: biển số sai
            ("59B-16469", True, 0, False),        # negative: blacklist
            ("59B-16469", False, 100_001, False), # negative: vượt giới hạn nợ
        ],
    )
    def test_negative_can_enter_conditions(self, plate, blacklisted, debt, expected):
        if blacklisted:
            self.lot.blacklist.add(plate)
        self.lot.debts[plate] = debt

        assert self.lot.can_enter(plate) is expected

    @pytest.mark.parametrize(
        "plate, blacklisted, debt",
        [
            ("59b-16469", False, 0),        # biển số không hợp lệ
            ("59B-16469", True, 0),         # nằm trong blacklist
            ("59B-16469", False, 100_000),  # nợ không dưới 100.000đ
        ],
    )
    def test_negative_check_in_rejected_when_not_allowed(
        self, plate, blacklisted, debt
    ):
        if blacklisted:
            self.lot.blacklist.add(plate)
        self.lot.debts[plate] = debt

        before_occupied = self.lot.occupied
        before_inside = self.lot.inside.copy()

        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "MOTORBIKE", self.time_in)

        assert self.lot.occupied == before_occupied
        assert self.lot.inside == before_inside


# REQ-07
class TestReq07CheckInSuccess(ParkingLotCase):
    def test_positive_check_in_successfully_records_vehicle(self):
        result = self.lot.check_in(
            self.plate, "MOTORBIKE", self.time_in
        )

        assert result is None
        assert self.lot.occupied == 1
        assert self.plate in self.lot.inside
        assert self.lot.inside[self.plate] == (
            "MOTORBIKE",
            self.time_in,
        )

    def test_edge_check_in_fills_last_available_space(self):
        self.lot.occupied = 2
        self.lot.inside["59B-12345"] = ("CAR", self.time_in)
        self.lot.inside["59B-12346"] = ("MOTORBIKE", self.time_in)

        result = self.lot.check_in(
            "59B-12347", "MOTORBIKE", self.time_in
        )

        assert result is None
        assert self.lot.occupied == 3
        assert len(self.lot.inside) == 3
        assert "59B-12347" in self.lot.inside

    def test_negative_check_in_with_invalid_vehicle_raises(self):
        before_occupied = self.lot.occupied
        before_inside = self.lot.inside.copy()

        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(
                self.plate, "TRUCK", self.time_in
            )

        assert self.lot.occupied == before_occupied
        assert self.lot.inside == before_inside


# REQ-08
class TestReq08LotFull(ParkingLotCase):
    def test_negative_check_in_when_lot_is_full_keeps_state_unchanged(self):
        self.lot.occupied = 3
        self.lot.inside = {
            "59B-11111": ("CAR", self.time_in),
            "59B-22222": ("MOTORBIKE", self.time_in),
            "59B-33333": ("CAR", self.time_in),
        }

        before_occupied = self.lot.occupied
        before_inside = self.lot.inside.copy()
        before_revenue = self.lot.revenue

        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(
                "59B-44444", "MOTORBIKE", self.time_in
            )

        assert self.lot.occupied == before_occupied
        assert self.lot.inside == before_inside
        assert self.lot.revenue == before_revenue

    def test_edge_check_in_when_min_capacity_is_full(self):
        min_capacity_lot = ParkingLot(capacity=1)
        min_capacity_lot.check_in("59B-11111", "MOTORBIKE", self.time_in)

        with pytest.raises(ValueError, match="LOT_FULL"):
            min_capacity_lot.check_in(
                "59B-22222", "MOTORBIKE", self.time_in
            )

        assert min_capacity_lot.occupied == 1
        assert min_capacity_lot.inside == {"59B-11111": ("MOTORBIKE", self.time_in)}


# REQ-09
class TestReq09AlreadyInside(ParkingLotCase):
    def test_negative_check_in_duplicate_vehicle_keeps_state_unchanged(self):
        self.add_vehicle_inside()

        before_occupied = self.lot.occupied
        before_inside = self.lot.inside.copy()
        before_revenue = self.lot.revenue

        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(
                self.plate, "MOTORBIKE", self.time_out
            )

        assert self.lot.occupied == before_occupied
        assert self.lot.inside == before_inside
        assert self.lot.revenue == before_revenue

    def test_negative_check_in_duplicate_vehicle_does_not_add_another_record(self):
        self.add_vehicle_inside()

        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(
                self.plate, "CAR", self.time_out
            )

        assert len(self.lot.inside) == 1
        assert self.lot.inside[self.plate] == (
            "MOTORBIKE",
            self.time_in,
        )


# REQ-10
class TestReq10CheckOutSuccess(ParkingLotCase):
    def test_positive_check_out_returns_fee_and_updates_state(self):
        self.add_vehicle_inside()

        fee = self.lot.check_out(
            self.plate, self.time_out, lost_ticket=False
        )

        assert fee == 5_000
        assert self.lot.occupied == 0
        assert self.plate not in self.lot.inside
        assert self.lot.revenue == 5_000

    def test_positive_check_out_accumulates_revenue(self):
        self.add_vehicle_inside(
            plate="59B-11111",
            vehicle="MOTORBIKE",
            time_in=datetime.strptime("09:00", "%H:%M"),
        )
        self.add_vehicle_inside(
            plate="59B-22222",
            vehicle="CAR",
            time_in=datetime.strptime("09:00", "%H:%M"),
        )

        fee_motorbike = self.lot.check_out(
            "59B-11111",
            datetime.strptime("11:00", "%H:%M"),
            lost_ticket=False,
        )
        fee_car = self.lot.check_out(
            "59B-22222",
            datetime.strptime("11:00", "%H:%M"),
            lost_ticket=False,
        )

        assert fee_motorbike == 5_000
        assert fee_car == 20_000
        assert self.lot.revenue == 25_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}


# REQ-11
class TestReq11CheckOutNotInside(ParkingLotCase):
    def test_negative_check_out_vehicle_not_inside_raises(self):
        self.add_vehicle_inside(
            plate="59B-11111",
            vehicle="MOTORBIKE",
            time_in=self.time_in,
        )
        before_occupied = self.lot.occupied
        before_inside = self.lot.inside.copy()
        before_revenue = self.lot.revenue

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(
                "59B-99999", self.time_out, lost_ticket=False
            )

        assert self.lot.occupied == before_occupied
        assert self.lot.inside == before_inside
        assert self.lot.revenue == before_revenue

    def test_negative_check_out_empty_lot_raises_not_inside(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(
                self.plate, self.time_out, lost_ticket=False
            )

        assert self.lot.occupied == 0
        assert self.lot.inside == {}
        assert self.lot.revenue == 0


# REQ-12
class TestReq12LostTicket(ParkingLotCase):
    def test_positive_check_out_with_lost_ticket_adds_surcharge_to_fee_and_revenue(
        self,
    ):
        self.add_vehicle_inside(
            plate="59B-12345",
            vehicle="MOTORBIKE",
            time_in=datetime.strptime("09:05", "%H:%M"),
        )

        fee = self.lot.check_out(
            "59B-12345",
            datetime.strptime("11:00", "%H:%M"),
            lost_ticket=True,
        )

        assert fee == 55_000
        assert self.lot.revenue == 55_000
        assert self.lot.occupied == 0
        assert "59B-12345" not in self.lot.inside

    def test_edge_check_out_lost_ticket_when_motorbike_fee_reaches_cap(self):
        self.add_vehicle_inside(
            plate="59B-77777",
            vehicle="MOTORBIKE",
            time_in=datetime.strptime("06:00", "%H:%M"),
        )

        fee = self.lot.check_out(
            "59B-77777",
            datetime.strptime("23:00", "%H:%M"),
            lost_ticket=True,
        )

        assert fee == 80_000
        assert self.lot.revenue == 80_000
        assert self.lot.occupied == 0
        assert "59B-77777" not in self.lot.inside
