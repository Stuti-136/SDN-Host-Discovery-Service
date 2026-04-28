from pox.core import core
import pox.openflow.libopenflow_01 as of
import time

log = core.getLogger()

# Store host data (acts like database)
hosts = {}

# Timeout (seconds)
TIMEOUT = 10


def _handle_ConnectionUp(event):
    log.info(f"Switch {event.dpid} connected")


def _handle_PacketIn(event):
    packet = event.parsed
    dpid = event.dpid
    in_port = event.port

    if not packet.parsed:
        return

    src_mac = packet.src

    # If new host → add and print
    if src_mac not in hosts:
        hosts[src_mac] = {
            "switch": dpid,
            "port": in_port,
            "last_seen": time.time()
        }

        log.info(f"New Host Added: MAC={src_mac} Switch={dpid} Port={in_port}")
        display_hosts()
    else:
        # Only update time (no printing)
        hosts[src_mac]["last_seen"] = time.time()

    # Remove inactive hosts
    remove_inactive_hosts()

    # Learning switch behavior
    dst_mac = packet.dst

    if dst_mac in hosts:
        out_port = hosts[dst_mac]["port"]
    else:
        out_port = of.OFPP_FLOOD

    # Install flow rule in switch
    flow_mod = of.ofp_flow_mod()
    flow_mod.match.dl_dst = dst_mac
    flow_mod.actions.append(of.ofp_action_output(port=out_port))
    event.connection.send(flow_mod)

    # Send current packet also
    msg = of.ofp_packet_out()
    msg.data = event.ofp
    msg.actions.append(of.ofp_action_output(port=out_port))
    event.connection.send(msg)


def remove_inactive_hosts():
    current_time = time.time()
    to_remove = []

    for mac, info in hosts.items():
        if current_time - info["last_seen"] > TIMEOUT:
            to_remove.append(mac)

    for mac in to_remove:
        del hosts[mac]
        log.info(f"Host Removed (timeout): MAC={mac}")
        display_hosts()


def display_hosts():
    log.info("---- Host Table ----")
    for mac, info in hosts.items():
        log.info(f"{mac} -> Switch {info['switch']} Port {info['port']}")
    log.info("--------------------")


def launch():
    core.openflow.addListenerByName("ConnectionUp", _handle_ConnectionUp)
    core.openflow.addListenerByName("PacketIn", _handle_PacketIn)
    log.info("SDN Host Discovery + Learning Switch Started")
