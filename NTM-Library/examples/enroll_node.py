"""Fill the values, then run: python enroll_node.py   (or just use: ntm-mesh join ...)"""
import asyncio
from ntm_mesh import EnrollmentForm

form = EnrollmentForm(
    server_url="https://ntm-controller.example",
    enroll_token="ntmenroll_...",          # one-use token from the dashboard (Nodes -> New token)
    name="my-node",
    internal_address="10.10.0.12",         # the address other nodes can reach this machine on
    peer_port=7443,
)

if __name__ == "__main__":
    print(asyncio.run(form.submit()))
    print("After approval run:  ntm-mesh run")
