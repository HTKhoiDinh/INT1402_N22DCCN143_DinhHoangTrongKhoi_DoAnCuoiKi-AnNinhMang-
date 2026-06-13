from scapy.all import get_if_list, conf


def main():
    print("========== DANH SÁCH INTERFACE ==========")

    interfaces = get_if_list()

    for index, iface in enumerate(interfaces):
        print(f"{index}: {iface}")

    print("\n========== INTERFACE MẶC ĐỊNH ==========")
    print(conf.iface)

    print("\nGợi ý:")
    print("- Nếu dùng Wi-Fi, hãy tìm interface có chữ Wi-Fi hoặc Wireless")
    print("- Nếu dùng dây mạng, hãy tìm interface có chữ Ethernet")
    print("- Nếu không rõ, gửi ảnh kết quả cho mình")


if __name__ == "__main__":
    main()