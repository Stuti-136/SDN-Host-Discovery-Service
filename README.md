# SDN Host Discovery and Learning Switch
A simple Software Defined Networking (SDN) project built using POX and Mininet. This project demonstrates host discovery, host tracking, timeout-based host removal, and basic learning switch functionality. It also uses a simple in-memory database implemented with a Python dictionary to store and manage host information.

## Features
- Automatically discovers hosts when they send packets
- Stores host details (MAC address, switch, port, last seen time)
- Removes inactive hosts after a timeout
- Implements learning switch behavior
- Installs flow rules dynamically in the switch

## Technologies Used
- Python
- POX Controller
- Mininet
- OpenFlow 1.0

## Project Topology
- 1 Switch (s1)
- 3 Hosts (h1, h2, h3)
- Remote POX Controller

## How It Works
1. A host sends a packet.
2. If the switch has no matching flow rule, it sends a PacketIn message to the controller.
3. The controller learns the host's MAC address, switch, and port.
4. Host information is stored in an in-memory database (Python dictionary).
5. If the destination host is known, the packet is forwarded directly.
6. Otherwise, the packet is flooded.
7. A flow rule is installed in the switch for future packets.

## In-Memory Database Structure
```python
hosts = {
    MAC_address: {
        "switch": switch_id,
        "port": port_number,
        "last_seen": timestamp
    }
}
```

## Prerequisites
- Ubuntu/Linux
- Python 3.6–3.9 (recommended for POX)
- POX Controller
- Mininet

## Running the Project
### Step 1: Start POX Controller
```bash
cd ~/pox
./pox.py host_discovery
```

### Step 2: Start Mininet
```bash
sudo mn --topo single,3 --controller=remote,ip=127.0.0.1,port=6633
```

### Step 3: Test Connectivity
```bash
pingall
```

### Step 4: Ping Between Specific Hosts
```bash
h1 ping -c 4 h2
```

### Step 5: Simulate Host Failure
```bash
h2 ifconfig h2-eth0 down
```

### Step 6: Check Flow Rules
Open a new terminal and run:

```bash
sudo ovs-ofctl dump-flows s1
```

## Sample Output
- New host detection
- Host table updates
- Host removal after timeout
- Installed flow rules in switch

## License
This project is for educational purposes.
