"""Vietnamese display labels for common Yelp business categories and US states."""

# Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `CATEGORY_VI`.
CATEGORY_VI = {
    'Restaurants': 'Nhà hàng', 'Food': 'Đồ ăn & thức uống', 'Shopping': 'Mua sắm',
    'Home Services': 'Dịch vụ nhà cửa', 'Beauty & Spas': 'Làm đẹp & spa',
    'Nightlife': 'Giải trí ban đêm', 'Health & Medical': 'Y tế & chăm sóc sức khỏe',
    'Local Services': 'Dịch vụ địa phương', 'Bars': 'Quán bar', 'Automotive': 'Ô tô & xe cộ',
    'Event Planning & Services': 'Tổ chức sự kiện', 'Sandwiches': 'Bánh mì sandwich',
    'American (Traditional)': 'Món Mỹ truyền thống', 'Active Life': 'Thể thao & hoạt động',
    'Pizza': 'Pizza', 'Coffee & Tea': 'Cà phê & trà', 'Fast Food': 'Đồ ăn nhanh',
    'Breakfast & Brunch': 'Ăn sáng & brunch', 'American (New)': 'Món Mỹ hiện đại',
    'Hotels & Travel': 'Khách sạn & du lịch', 'Home & Garden': 'Nhà cửa & làm vườn',
    'Fashion': 'Thời trang', 'Burgers': 'Hamburger', 'Arts & Entertainment': 'Nghệ thuật & giải trí',
    'Auto Repair': 'Sửa chữa ô tô', 'Hair Salons': 'Tiệm làm tóc', 'Nail Salons': 'Tiệm làm móng',
    'Mexican': 'Món Mexico', 'Italian': 'Món Ý', 'Specialty Food': 'Thực phẩm đặc sản',
    'Doctors': 'Bác sĩ', 'Pets': 'Thú cưng', 'Real Estate': 'Bất động sản',
    'Seafood': 'Hải sản', 'Fitness & Instruction': 'Thể hình & huấn luyện',
    'Professional Services': 'Dịch vụ chuyên nghiệp', 'Hair Removal': 'Triệt/làm sạch lông',
    'Desserts': 'Món tráng miệng', 'Chinese': 'Món Trung Hoa', 'Bakeries': 'Tiệm bánh',
    'Grocery': 'Cửa hàng tạp hóa', 'Salad': 'Món salad', 'Hotels': 'Khách sạn',
    'Chicken Wings': 'Cánh gà', 'Cafes': 'Quán cà phê', 'Ice Cream & Frozen Yogurt': 'Kem & sữa chua đông lạnh',
    'Caterers': 'Dịch vụ tiệc ăn uống', 'Pet Services': 'Dịch vụ thú cưng',
    'Dentists': 'Nha sĩ', 'Skin Care': 'Chăm sóc da', 'Venues & Event Spaces': 'Địa điểm tổ chức sự kiện',
    'Tires': 'Lốp xe', 'Beer': 'Bia', 'Wine & Spirits': 'Rượu vang & rượu mạnh',
    'Delis': 'Cửa hàng đồ ăn chế biến sẵn', 'Oil Change Stations': 'Thay dầu xe',
    'Waxing': 'Wax lông', 'Contractors': 'Nhà thầu xây dựng', "Women's Clothing": 'Thời trang nữ',
    'Massage': 'Mát-xa', 'Sports Bars': 'Quán bar thể thao', 'Day Spas': 'Spa trong ngày',
    'General Dentistry': 'Nha khoa tổng quát', 'Education': 'Giáo dục',
    'Flowers & Gifts': 'Hoa & quà tặng', 'Auto Parts & Supplies': 'Phụ tùng ô tô',
    'Apartments': 'Căn hộ', 'Convenience Stores': 'Cửa hàng tiện lợi', 'Home Decor': 'Trang trí nhà cửa',
    'Gyms': 'Phòng tập thể hình', 'Japanese': 'Món Nhật', 'Pubs': 'Quán rượu kiểu pub',
    'Cocktail Bars': 'Quán cocktail', 'Sushi Bars': 'Quán sushi', 'Barbeque': 'Đồ nướng BBQ',
    'Juice Bars & Smoothies': 'Nước ép & sinh tố', 'Barbers': 'Tiệm cắt tóc nam',
    'Car Dealers': 'Đại lý ô tô', 'Sporting Goods': 'Đồ thể thao', 'Accessories': 'Phụ kiện',
    'Cosmetic Dentists': 'Nha khoa thẩm mỹ', 'Drugstores': 'Hiệu thuốc',
    'Local Flavor': 'Đặc sản địa phương', 'Furniture Stores': 'Cửa hàng nội thất',
    'Pet Groomers': 'Dịch vụ chăm sóc/làm đẹp thú cưng', 'Asian Fusion': 'Món Á kết hợp',
    'Cosmetics & Beauty Supply': 'Mỹ phẩm & đồ làm đẹp', 'Jewelry': 'Trang sức',
    'Steakhouses': 'Nhà hàng bít tết', 'Diners': 'Quán ăn kiểu Mỹ', 'Financial Services': 'Dịch vụ tài chính',
    'Trainers': 'Huấn luyện viên', 'Hair Stylists': 'Nhà tạo mẫu tóc', 'Arts & Crafts': 'Nghệ thuật & thủ công',
    'Department Stores': 'Trung tâm bách hóa', 'Electronics': 'Điện tử', 'Veterinarians': 'Bác sĩ thú y',
    'Massage Therapy': 'Trị liệu mát-xa', 'Pet Sitting': 'Trông giữ thú cưng', 'Eyelash Service': 'Dịch vụ mi mắt',
    'Food Trucks': 'Xe bán đồ ăn', "Men's Clothing": 'Thời trang nam', 'Mediterranean': 'Món Địa Trung Hải',
    'Body Shops': 'Sửa chữa thân vỏ ô tô', 'Public Services & Government': 'Dịch vụ công & chính quyền',
    'Heating & Air Conditioning/HVAC': 'Sưởi ấm & điều hòa', 'Lounges': 'Quán lounge',
    'Wine Bars': 'Quán rượu vang', 'IT Services & Computer Repair': 'Dịch vụ CNTT & sửa máy tính',
    'Vegetarian': 'Món chay', 'Vegan': 'Món thuần chay', 'Laundry Services': 'Dịch vụ giặt ủi',
    'Medical Centers': 'Trung tâm y tế', 'Optometrists': 'Bác sĩ đo mắt', 'Plumbing': 'Dịch vụ ống nước',
    'Gas Stations': 'Trạm xăng', 'Music Venues': 'Địa điểm biểu diễn âm nhạc', 'Donuts': 'Bánh donut',
    'Dry Cleaning & Laundry': 'Giặt khô & giặt ủi', 'Party & Event Planning': 'Tổ chức tiệc & sự kiện',
    'Soup': 'Món súp', 'Food Delivery Services': 'Dịch vụ giao đồ ăn', 'Pet Stores': 'Cửa hàng thú cưng',
    'Tacos': 'Bánh taco', 'Shoe Stores': 'Cửa hàng giày', 'Eyewear & Opticians': 'Kính mắt & cửa hàng kính',
    'Southern': 'Món miền Nam nước Mỹ', 'Parks': 'Công viên', 'Books': 'Sách',
    'Mags': 'Tạp chí', 'Music & Video': 'Âm nhạc & video', 'Makeup Artists': 'Chuyên viên trang điểm',
    'Thai': 'Món Thái', 'Car Wash': 'Rửa xe', 'Florists': 'Cửa hàng hoa',
    'Building Supplies': 'Vật liệu xây dựng', 'Mobile Phones': 'Điện thoại di động',
    'Movers': 'Dịch vụ chuyển nhà', 'Yoga': 'Yoga', 'Specialty Schools': 'Trường đào tạo chuyên ngành',
    'Cajun/Creole': 'Món Cajun/Creole', 'Tex-Mex': 'Món Tex-Mex', 'Auto Detailing': 'Chăm sóc xe chuyên sâu',
    'Landscaping': 'Thiết kế & chăm sóc cảnh quan', 'Nurseries & Gardening': 'Vườn ươm & làm vườn',
    'Appliances': 'Thiết bị gia dụng', 'Beer Bar': 'Quán bia', 'Discount Store': 'Cửa hàng giảm giá',
    'Breweries': 'Nhà máy bia', 'Transportation': 'Giao thông & vận chuyển', 'Vietnamese': 'Món Việt',
    'Home Cleaning': 'Dọn dẹp nhà cửa', 'Tours': 'Chuyến tham quan', 'Sewing & Alterations': 'May vá & sửa quần áo',
    'Indian': 'Món Ấn Độ', "Men's Hair Salons": 'Tiệm tóc nam', 'Latin American': 'Món Mỹ Latinh',
    'Chicken Shop': 'Quán gà', 'Appliances & Repair': 'Thiết bị gia dụng & sửa chữa',
    'Real Estate Services': 'Dịch vụ bất động sản', 'Greek': 'Món Hy Lạp', 'Korean': 'Món Hàn',
    'French': 'Món Pháp', 'Mediterranean': 'Món Địa Trung Hải', 'African': 'Món châu Phi',
    'German': 'Món Đức', 'Caribbean': 'Món Caribe', 'Filipino': 'Món Philippines',
    'Brazilian': 'Món Brazil', 'Lebanese': 'Món Lebanon', 'Moroccan': 'Món Morocco',
    'Russian': 'Món Nga', 'Turkish': 'Món Thổ Nhĩ Kỳ', 'Hawaiian': 'Món Hawaii',
    'Ethiopian': 'Món Ethiopia', 'Pakistani': 'Món Pakistan', 'Persian/Iranian': 'Món Ba Tư/Iran',
    'Afghan': 'Món Afghanistan', 'Spanish': 'Món Tây Ban Nha', 'Australian': 'Món Úc',
    'Cambodian': 'Món Campuchia', 'Laotian': 'Món Lào', 'Malaysian': 'Món Malaysia',
    'Singaporean': 'Món Singapore', 'Taiwanese': 'Món Đài Loan', 'Indonesian': 'Món Indonesia',
    'British': 'Món Anh', 'Irish': 'Món Ireland', 'Argentine': 'Món Argentina',
    'Peruvian': 'Món Peru', 'Colombian': 'Món Colombia', 'Cuban': 'Món Cuba',
    'Dominican': 'Món Dominica', 'Puerto Rican': 'Món Puerto Rico', 'Venezuelan': 'Món Venezuela',
    'Falafel': 'Món falafel', 'Poke': 'Món poke', 'Ramen': 'Mì ramen', 'Tapas/Small Plates': 'Tapas & món nhỏ',
    'Pasta Shops': 'Quán mì Ý', 'Hot Dogs': 'Xúc xích hot dog', 'Pancakes': 'Bánh kếp',
    'Waffles': 'Bánh waffle', 'Poke': 'Món poke', 'Bubble Tea': 'Trà sữa trân châu',
    'Acai Bowls': 'Tô trái cây açaí', 'Tea Rooms': 'Phòng trà', 'Patisserie/Cake Shop': 'Tiệm bánh ngọt',
    'Food Court': 'Khu ẩm thực', 'Vitamins & Supplements': 'Vitamin & thực phẩm bổ sung',
    'Organic Stores': 'Cửa hàng thực phẩm hữu cơ', 'Farmers Market': 'Chợ nông sản',
    'Mobile Phone Repair': 'Sửa điện thoại', 'Internet Service Providers': 'Nhà cung cấp internet',
    'Apartments': 'Căn hộ', 'Car Rental': 'Thuê xe', 'Airports': 'Sân bay',
    'Bed & Breakfast': 'Nhà nghỉ kèm bữa sáng', 'Hostels': 'Nhà trọ tập thể', 'Campgrounds': 'Khu cắm trại',
    'Resorts': 'Khu nghỉ dưỡng', 'Travel Services': 'Dịch vụ du lịch', 'Taxi': 'Taxi',
    'Airport Shuttles': 'Xe đưa đón sân bay', 'Bike Rentals': 'Thuê xe đạp', 'Boating': 'Đi thuyền',
    'Hiking': 'Đi bộ đường dài', 'Golf': 'Sân golf', 'Swimming Pools': 'Hồ bơi',
    'Museums': 'Bảo tàng', 'Performing Arts': 'Nghệ thuật biểu diễn', 'Movie Theaters': 'Rạp chiếu phim',
    'Music & DVDs': 'Nhạc & DVD', 'Bowling': 'Bowling', 'Arcades': 'Khu trò chơi điện tử',
    'Escape Games': 'Trò chơi giải đố thoát phòng', 'Amusement Parks': 'Công viên giải trí',
    'Wedding Planning': 'Tổ chức đám cưới', 'Photographers': 'Nhiếp ảnh gia', ' DJs': 'DJ',
    'Printing Services': 'Dịch vụ in ấn', 'Translation Services': 'Dịch vụ dịch thuật',
    'Pet Training': 'Huấn luyện thú cưng', 'Animal Shelters': 'Trung tâm cứu hộ động vật',
    'Child Care & Day Care': 'Trông trẻ & nhà trẻ', 'Preschools': 'Trường mầm non',
    'Tutoring Centers': 'Trung tâm gia sư', 'Libraries': 'Thư viện', 'Colleges & Universities': 'Cao đẳng & đại học',
    'Urgent Care': 'Chăm sóc y tế khẩn cấp', 'Hospitals': 'Bệnh viện', 'Pharmacy': 'Nhà thuốc',
    'Chiropractors': 'Bác sĩ chỉnh hình', 'Physical Therapy': 'Vật lý trị liệu',
    'Mental Health': 'Sức khỏe tinh thần', 'Optometrists': 'Bác sĩ đo thị lực',
    'Orthodontists': 'Bác sĩ chỉnh nha', 'Pediatric Dentists': 'Nha sĩ nhi khoa',
    'Acupuncture': 'Châm cứu', 'Counseling & Mental Health': 'Tư vấn & sức khỏe tinh thần',
    'Gyms': 'Phòng tập thể hình', 'Martial Arts': 'Võ thuật', 'Dance Studios': 'Trường dạy nhảy',
    'Pilates': 'Pilates', 'Rock Climbing': 'Leo núi trong nhà', 'Bike Shop': 'Cửa hàng xe đạp',
    'Auto Parts & Supplies': 'Phụ tùng ô tô', 'Car Dealers': 'Đại lý ô tô', 'Motorcycle Dealers': 'Đại lý xe máy',
    'Towing': 'Cứu hộ xe', 'Parking': 'Bãi đỗ xe', 'Self Storage': 'Kho tự lưu trữ',
    'Interior Design': 'Thiết kế nội thất', 'Plumbing': 'Dịch vụ ống nước', 'Electricians': 'Thợ điện',
    'Roofing': 'Dịch vụ mái nhà', 'Painters': 'Thợ sơn', 'Carpenters': 'Thợ mộc',
    'Pest Control': 'Diệt côn trùng', 'Security Systems': 'Hệ thống an ninh', 'Appliances & Repair': 'Thiết bị gia dụng & sửa chữa',
    'Banks & Credit Unions': 'Ngân hàng & quỹ tín dụng', 'Accountants': 'Kế toán', 'Insurance': 'Bảo hiểm',
    'Lawyers': 'Luật sư', 'Notaries': 'Công chứng viên', 'Employment Agencies': 'Công ty tuyển dụng',
    'Marketing': 'Tiếp thị', 'Graphic Design': 'Thiết kế đồ họa', 'Web Design': 'Thiết kế website',
    'Shipping Centers': 'Điểm gửi hàng', 'Post Offices': 'Bưu điện', 'Courier & Delivery Services': 'Giao nhận & chuyển phát',
    'Gift Shops': 'Cửa hàng quà tặng', 'Hardware Stores': 'Cửa hàng dụng cụ & vật liệu',
    'Art Galleries': 'Phòng trưng bày nghệ thuật', 'Medical Spas': 'Spa y tế/thẩm mỹ',
    'Gluten-Free': 'Thực phẩm không gluten', 'Kitchen & Bath': 'Thiết bị bếp & phòng tắm',
    'Property Management': 'Quản lý bất động sản', 'Used': 'Hàng đã qua sử dụng',
    'Vintage & Consignment': 'Đồ cổ điển & ký gửi', 'Oral Surgeons': 'Bác sĩ phẫu thuật răng hàm mặt',
    'Comfort Food': 'Món ăn quen thuộc', 'Bagels': 'Bánh mì vòng bagel', 'Auto Glass Services': 'Kính ô tô',
    'Endodontists': 'Bác sĩ nội nha', 'Tobacco Shops': 'Cửa hàng thuốc lá', 'Tanning': 'Dịch vụ làm rám da',
    'Ethnic Food': 'Ẩm thực dân tộc', 'Transmission Repair': 'Sửa hộp số ô tô', 'Antiques': 'Đồ cổ',
    'Dive Bars': 'Quán bar bình dân', 'Mattresses': 'Nệm', 'Hair Extensions': 'Nối tóc',
    'Buffets': 'Nhà hàng buffet', 'Flooring': 'Sàn nhà', 'Cheesesteaks': 'Bánh mì bít tết phô mai',
    'Thrift Stores': 'Cửa hàng đồ cũ', 'Tattoo': 'Xăm hình', 'Health Markets': 'Cửa hàng thực phẩm sức khỏe',
    'Middle Eastern': 'Món Trung Đông', 'Sports Wear': 'Trang phục thể thao', 'Real Estate Agents': 'Môi giới bất động sản',
    'Tree Services': 'Dịch vụ chăm sóc cây', 'Water Heater Installation/Repair': 'Lắp đặt/sửa bình nước nóng',
    'Bridal': 'Cưới hỏi', 'Hobby Shops': 'Cửa hàng đồ sở thích', 'Meat Shops': 'Cửa hàng thịt',
    'Soul Food': 'Món soul food miền Nam nước Mỹ', 'Fruits & Veggies': 'Rau củ & trái cây',
    'Carpet Cleaning': 'Giặt thảm', 'Toy Stores': 'Cửa hàng đồ chơi', 'Gastropubs': 'Quán pub có món ăn',
    'Community Service/Non-Profit': 'Dịch vụ cộng đồng/phi lợi nhuận', 'Family Practice': 'Bác sĩ gia đình',
    'Electronics Repair': 'Sửa chữa đồ điện tử', 'Vape Shops': 'Cửa hàng thuốc lá điện tử',
    'Mobile Phone Accessories': 'Phụ kiện điện thoại', 'Diagnostic Services': 'Dịch vụ chẩn đoán',
    'Photography Stores & Services': 'Cửa hàng & dịch vụ nhiếp ảnh', 'Periodontists': 'Bác sĩ nha chu',
    'Bikes': 'Xe đạp', 'Blow Dry/Out Services': 'Dịch vụ sấy/tạo kiểu tóc', 'Eyebrow Services': 'Dịch vụ chân mày',
    'Windows Installation': 'Lắp đặt cửa sổ', 'Dance Clubs': 'Câu lạc bộ khiêu vũ',
    "Children's Clothing": 'Quần áo trẻ em', 'Festivals': 'Lễ hội', 'Weight Loss Centers': 'Trung tâm giảm cân',
    'Nutritionists': 'Chuyên gia dinh dưỡng', 'Used Car Dealers': 'Đại lý xe đã qua sử dụng',
    'Pet Boarding': 'Trông giữ thú cưng', 'Food Stands': 'Quầy bán đồ ăn', 'Cupcakes': 'Bánh cupcake',
    'Ophthalmologists': 'Bác sĩ nhãn khoa', 'Bookstores': 'Hiệu sách', 'Reflexology': 'Bấm huyệt bàn chân',
    'Junk Removal & Hauling': 'Thu gom & vận chuyển đồ bỏ', 'Telecommunications': 'Viễn thông',
    'Laser Hair Removal': 'Triệt lông bằng laser', 'Dry Cleaning': 'Giặt khô', 'Noodles': 'Mì',
    'Permanent Makeup': 'Trang điểm bán vĩnh viễn', 'Office Cleaning': 'Vệ sinh văn phòng',
    'Outdoor Gear': 'Dụng cụ dã ngoại', 'Piercing': 'Xỏ khuyên', 'Kids Activities': 'Hoạt động cho trẻ em',
    'Cosmetic Surgeons': 'Bác sĩ phẫu thuật thẩm mỹ', 'Masonry/Concrete': 'Xây gạch & bê tông',
    'Mortgage Brokers': 'Môi giới vay mua nhà', 'Halal': 'Món halal', 'Cinema': 'Rạp chiếu phim',
    'Street Vendors': 'Người bán hàng rong', 'Session Photography': 'Chụp ảnh theo buổi',
    'Candy Stores': 'Cửa hàng kẹo', 'Handyman': 'Thợ sửa chữa việc vặt', 'Damage Restoration': 'Khắc phục hư hại',
    'Windshield Installation & Repair': 'Lắp đặt & sửa kính chắn gió', 'Jewelry Repair': 'Sửa trang sức',
    'Wineries': 'Nhà máy rượu vang', 'Mailbox Centers': 'Dịch vụ hộp thư', 'Chocolatiers & Shops': 'Tiệm sô-cô-la',
    'Computers': 'Máy tính', 'Seafood Markets': 'Chợ hải sản', 'Boot Camps': 'Lớp tập boot camp',
    'Dermatologists': 'Bác sĩ da liễu', 'Lighting Fixtures & Equipment': 'Đèn & thiết bị chiếu sáng',
    'Spray Tanning': 'Làm rám da bằng phun', 'Watches': 'Đồng hồ', 'Karaoke': 'Karaoke',
    'Event Photography': 'Chụp ảnh sự kiện', 'Keys & Locksmiths': 'Làm chìa khóa & thợ khóa',
    'Gutter Services': 'Dịch vụ máng xối', 'Nail Technicians': 'Kỹ thuật viên làm móng',
    'Couriers & Delivery Services': 'Chuyển phát & giao hàng', 'Sports Clubs': 'Câu lạc bộ thể thao',
    'Pressure Washers': 'Vệ sinh bằng vòi áp lực', 'Auto Customization': 'Độ xe', 'Art Supplies': 'Đồ mỹ thuật',
    'Obstetricians & Gynecologists': 'Bác sĩ sản phụ khoa', 'Wraps': 'Món cuốn', 'Party Supplies': 'Đồ dùng tiệc',
    'Carpeting': 'Thảm trải sàn', 'Wheel & Rim Repair': 'Sửa bánh & mâm xe',
    'Landmarks & Historical Buildings': 'Danh thắng & công trình lịch sử',
    'Pool & Hot Tub Service': 'Dịch vụ hồ bơi & bồn tắm nóng', 'Shopping Centers': 'Trung tâm mua sắm',
    'Custom Cakes': 'Bánh đặt theo yêu cầu', 'Limos': 'Dịch vụ xe limousine', 'Sports Medicine': 'Y học thể thao',
    'Religious Organizations': 'Tổ chức tôn giáo', 'Home Inspectors': 'Kiểm định nhà ở',
    'Dog Walkers': 'Dắt chó đi dạo', 'Formal Wear': 'Trang phục dự tiệc trang trọng',
    'Coffee Roasteries': 'Xưởng rang cà phê', 'Door Sales/Installation': 'Bán & lắp đặt cửa',
    'Musical Instruments & Teachers': 'Nhạc cụ & giáo viên âm nhạc', 'Wholesale Stores': 'Cửa hàng bán sỉ',
    'Bike Repair/Maintenance': 'Sửa & bảo dưỡng xe đạp', 'Shaved Ice': 'Đá bào',
    'Laboratory Testing': 'Xét nghiệm phòng thí nghiệm', 'Air Duct Cleaning': 'Vệ sinh ống dẫn khí',
    'Packing Services': 'Dịch vụ đóng gói', 'Playgrounds': 'Sân chơi', 'Shades & Blinds': 'Rèm & mành',
    'Office Equipment': 'Thiết bị văn phòng', 'Canadian (New)': 'Món Canada hiện đại',
    'Hot Tub & Pool': 'Bồn tắm nóng & hồ bơi', 'Shoe Repair': 'Sửa giày', 'Floral Designers': 'Thiết kế hoa',
    'Gardeners': 'Dịch vụ làm vườn', 'Pediatricians': 'Bác sĩ nhi khoa', 'Cards & Stationery': 'Thiệp & văn phòng phẩm',
    'Taxis': 'Taxi', 'Car Stereo Installation': 'Lắp đặt âm thanh ô tô', 'Guns & Ammo': 'Súng & đạn dược',
    'Recreation Centers': 'Trung tâm sinh hoạt giải trí', 'Baby Gear & Furniture': 'Đồ dùng & nội thất trẻ em',
    'Art Classes': 'Lớp học mỹ thuật', 'Watch Repair': 'Sửa đồng hồ',
    'Landscape Architects': 'Kiến trúc sư cảnh quan', 'Tiling': 'Ốp lát gạch', 'Hookah Bars': 'Quán shisha',
    'Window Washing': 'Vệ sinh cửa sổ', 'Summer Camps': 'Trại hè', 'Car Window Tinting': 'Dán phim cách nhiệt ô tô',
    'Tapas Bars': 'Quán tapas', 'Orthopedists': 'Bác sĩ chỉnh hình', 'Glass & Mirrors': 'Kính & gương',
    'Elementary Schools': 'Trường tiểu học', 'Rehabilitation Center': 'Trung tâm phục hồi chức năng',
    'Naturopathic/Holistic': 'Y học tự nhiên/toàn diện', 'Smog Check Stations': 'Trạm kiểm tra khí thải',
    'Internal Medicine': 'Nội khoa', 'DJs': 'Dịch vụ DJ',
}

# Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `STATE_NAMES`.
STATE_NAMES = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California',
    'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'DC': 'District of Columbia',
    'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois',
    'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana',
    'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota',
    'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York',
    'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma',
    'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
    'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming',
}


# Chuyển nhãn ngành Yelp sang tiếng Việt khi có bản dịch.
def translate_categories(categories):
    """Translate known Yelp categories; retain unfamiliar source labels verbatim."""
    # Xử lý trường hợp `categories` rỗng hoặc có giá trị sai.
    if not categories:
        # Trả về `''` cho nơi gọi.
        return ''
    # Trả về kết quả của `join()` cho nơi gọi.
    return ', '.join(
        CATEGORY_VI.get(category.strip(), category.strip())
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for category in categories.split(',')
        # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
        if category.strip()
    )


# Tạo tên hiển thị từ mã bang hoặc tỉnh.
def state_display(state):
    """Expand a US state code while preserving its source abbreviation."""
    # Lưu kết quả của `strip()` vào `value`.
    value = (state or '').strip()
    # Lưu giá trị tra cứu hoặc giá trị mặc định từ `value.upper()` vào `full_name`.
    full_name = STATE_NAMES.get(value.upper())
    # Trả về giá trị được chọn theo điều kiện trên dòng này cho nơi gọi.
    return f'{full_name} ({value.upper()})' if full_name else value


# Ghép thành phố với tên bang hoặc tỉnh để hiển thị.
def location_display(city, state):
    """Show place names as supplied by Yelp, with readable US state and country."""
    # Lưu kết quả của `strip()` vào `city` (thành phố).
    city = (city or '').strip()
    # Lưu kết quả của `state_display()` vào `state` (bang).
    state = state_display(state)
    # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `parts`.
    parts = [part for part in (city, state, 'Hoa Kỳ' if state else '') if part]
    # Trả về kết quả của `join()` cho nơi gọi.
    return ', '.join(parts)
