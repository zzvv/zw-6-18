from typing import Optional, Tuple
import re


def extract_district(address: str) -> Optional[str]:
    if not address:
        return None
    patterns = [
        r'([\u4e00-\u9fa5]{2,}(?:区|县|旗|盟))',
        r'([\u4e00-\u9fa5]{2,}市辖区)',
        r'([\u4e00-\u9fa5]{2,}市)(?=[\u4e00-\u9fa5]*(?:镇|乡|街道|路|街|村|小区|园|苑|号|$))',
    ]
    city_prefixes = [
        '北京市', '上海市', '天津市', '重庆市',
        '广州市', '深圳市', '杭州市', '南京市', '成都市', '武汉市', '西安市',
        '苏州市', '郑州市', '长沙市', '沈阳市', '青岛市', '宁波市', '东莞市',
        '无锡市', '合肥市', '福州市', '厦门市', '济南市', '大连市', '宁波市',
        '石家庄市', '太原市', '长春市', '哈尔滨市', '南昌市', '南宁市',
        '海口市', '贵阳市', '昆明市', '拉萨市', '兰州市', '西宁市', '银川市',
        '乌鲁木齐市', '呼和浩特市', '唐山市', '保定市', '洛阳市', '襄阳市',
        '宜昌市', '岳阳市', '常德市', '衡阳市', '株洲市', '湘潭市',
    ]
    for pattern in patterns:
        m = re.search(pattern, address)
        if m:
            district = m.group(1)
            for p in city_prefixes:
                if district.startswith(p):
                    district = district[len(p):]
                    break
            if district:
                return district
    return None


def check_service_area_match(order_address: str, worker_service_area: str) -> Tuple[bool, Optional[str], Optional[str]]:
    if not worker_service_area:
        return False, None, None
    order_district = extract_district(order_address)
    worker_areas = [a.strip() for a in worker_service_area.replace("，", ",").split(",") if a.strip()]
    if not order_district:
        return True, None, worker_service_area
    for area in worker_areas:
        if area in order_district or order_district in area:
            return True, order_district, worker_service_area
    return False, order_district, worker_service_area
