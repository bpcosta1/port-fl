# Experimental networking

The infrastructure controller reconciles the experimental topology on a single-node K3s host. The Network Agent manages OVS bridges, inter-switch veth pairs and Linux Traffic Control settings. The controller manages Kubernetes workload and network attachment objects through the Kubernetes API. Multus delegates secondary Pod interface setup to OVS CNI, which attaches the interface to an existing bridge. [Multus CNI](https://github.com/k8snetworkplumbingwg/multus-cni), [OVS CNI](https://github.com/k8snetworkplumbingwg/ovs-cni).

| Topology component | Infrastructure mapping |
| --- | --- |
| Container node | Kubernetes Pod with a selected container image, CPU, memory, storage and configured interfaces. |
| Virtual switch | Open vSwitch bridge. |
| Switch-to-switch link | Linux veth pair with endpoints on the two bridges. Traffic Control and NetEm apply configured direction-specific latency, jitter, bandwidth and loss along the link. |
| Traffic generator | Containerized tool attached to the experimental network. Its profile specifies endpoints, traffic pattern, offered load and timing. |

![Experimental networking diagram](diagrams/generated/experimental-network.svg)

Dashed arrows represent management interactions. Solid lines represent experimental data-plane connections. Default Pod interfaces are omitted.

The default Kubernetes network provides management connectivity. Workload endpoint selection, route configuration and traffic enforcement keep FL exchanges and synthetic traffic on the declared experimental interfaces and paths. Pod attachment alone is insufficient to prevent bypass. Readiness covers intended connectivity and enforcement that blocks experimental traffic from using the default network as an alternate path.

The Network Agent observes bridge, interface and queueing configuration for reconciliation. The controller arranges for bridges to exist before workloads request attachment and for dependent resources to be removed before their underlying switches. Link profiles record settings and units for both directions as resolved for the Deployment. Exact traffic-control composition and measurement tolerances remain open. [Linux NetEm reference](https://www.man7.org/linux/man-pages/man8/tc-netem.8.html).

## Multi-host placement

A veth pair connects interfaces on one host. Adding a K3s worker gives the scheduler more capacity, but a path between experimental bridges on different hosts needs a separate inter-host transport. Its selection depends on the network GECAD permits between VMs. Before declaring a multi-host Deployment ready, verify actual Pod placement, bidirectional connectivity across the chosen transport, the point where each directional impairment applies, and isolation from default-network bypass.
