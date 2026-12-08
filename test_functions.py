import pytest
from datetime import datetime

from parking_app import (
    PRICE,
    DEBT_LIMIT,
    LOST_TICKET,
    is_valid_plate,
    parked_hours,
    parking_fee,
    occupancy_rate,
)

# UNIT TEST CHO CÁC HÀM THUẦN


class TestReq01ValidPlate:
    def test_positive_plate_format(self):
        assert is_valid_plate("59B-16469") is True

    @pytest.mark.parametrize(
        "plate, expected",
        [
            ("00A-00000", True),  # edge: biên dưới
            ("99Z-99999", True),  # edge: biên trên
        ],
    )
    def test_edge_plate_format(self, plate, expected):
        assert is_valid_plate(plate) is expected

    @pytest.mark.parametrize(
        "plate, expected",
        [
            ("59b-16469", False),   # negative: chữ thường
            ("59B16469", False),    # negative: thiếu dấu gạch nối
            ("59B-1646", False),    # negative: thiếu một chữ số
            ("159B-16469", False),  # negative: thừa chữ số đầu
            ("59BB-16469", False),  # negative: thừa chữ cái
        ],
    )
    def test_negative_plate_format(self, plate, expected):
        assert is_valid_plate(plate) is expected


class TestReq02ParkedHours:
    @pytest.mark.parametrize(
        "time_in, time_out, expected",
        [
            ("08:00", "08:30", 1),  # positive: 30 phút
            ("08:00", "09:10", 2),  # positive: 70 phút
        ],
    )
    def test_positive_parked_hours_rounding(self, time_in, time_out, expected):
        start = datetime.strptime(time_in, "%H:%M")
        end = datetime.strptime(time_out, "%H:%M")
        assert parked_hours(start, end) == expected

    @pytest.mark.parametrize(
        "time_in, time_out, expected",
        [
            ("08:00", "08:00", 1),  # edge: 0 phút, tối thiểu 1 giờ
            ("08:00", "08:59", 1),  # edge: 59 phút
            ("08:00", "09:00", 1),  # edge: đúng 60 phút
            ("08:00", "09:01", 2),  # edge: 61 phút
            ("08:00", "10:00", 2),  # edge: đúng 120 phút
            ("08:00", "10:01", 3),  # edge: 121 phút
        ],
    )
    def test_edge_parked_hours_rounding(self, time_in, time_out, expected):
        start = datetime.strptime(time_in, "%H:%M")
        end = datetime.strptime(time_out, "%H:%M")
        assert parked_hours(start, end) == expected

    def test_negative_time_out_before_time_in(self):
        start = datetime.strptime("10:00", "%H:%M")
        end = datetime.strptime("09:30", "%H:%M")

        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(start, end)


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize(
        "hours, expected",
        [
            (2, 5_000),  # positive: trong gói đầu
            (6, 9_000),  # positive: có giờ thêm
        ],
    )
    def test_positive_motorbike_fee(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 5_000),    # edge: giờ đầu
            (4, 5_000),    # edge: giờ cuối của gói đầu
            (5, 7_000),    # edge: giờ đầu tiên tính thêm
            (16, 29_000),  # edge: ngay trước mức trần
            (17, 30_000),  # edge: chạm mức trần
            (25, 30_000),  # edge: vượt mức trần
        ],
    )
    def test_edge_motorbike_fee(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_motorbike_invalid_hours(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)


class TestReq04CarFee:
    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 20_000),  # positive: trong gói đầu
            (5, 50_000),  # positive: có giờ thêm
        ],
    )
    def test_positive_car_fee(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (2, 20_000),    # edge: giờ cuối của gói đầu
            (3, 30_000),    # edge: giờ đầu tiên tính thêm
            (19, 190_000),  # edge: ngay trước mức trần
            (20, 200_000),  # edge: chạm mức trần
            (25, 200_000),  # edge: vượt mức trần
        ],
    )
    def test_edge_car_fee(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize("vehicle", ["TRUCK", "car", "BICYCLE"])
    def test_negative_invalid_vehicle(self, vehicle):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, 5)


class TestReq05OccupancyRate:
    @pytest.mark.parametrize(
        "occupied, capacity, expected",
        [
            (1, 3, 33.3333),  # positive: tỉ lệ lấp đầy
            (5, 10, 50.0),    # positive: lấp đầy một nửa
        ],
    )
    def test_positive_occupancy_rate(self, occupied, capacity, expected):
        assert occupancy_rate(occupied, capacity) == pytest.approx(
            expected, abs=1e-4
        )

    @pytest.mark.parametrize(
        "occupied, capacity, expected",
        [
            (0, 10, 0.0),     # edge: bãi trống
            (10, 10, 100.0),  # edge: bãi đầy
        ],
    )
    def test_edge_occupancy_rate(self, occupied, capacity, expected):
        assert occupancy_rate(occupied, capacity) == pytest.approx(
            expected, abs=1e-4
        )

    @pytest.mark.parametrize("capacity", [0, -5])
    def test_negative_invalid_capacity(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(0, capacity)
