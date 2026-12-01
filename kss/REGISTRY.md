# REGISTRY.md -- central component index
# Plain ASCII. The canonical place that says WHERE each component lives.
# Components are REFERENCED IN PLACE (path + host). They do not have to physically
# move here; this file points at them. Physical consolidation, if ever wanted, is
# a separate deliberate move -- never a side effect.
# Add a row whenever a new component like these comes into being.

## How to read a row
  name        -- what we call it
  what        -- one line on its job
  host        -- which machine it runs/lives on
  netname     -- private-network node name + address, if it has one. The name
                 a person types. Stale registrations survive renames, so record the
                 CURRENT one and retire the old via RETIRED.md.
  guest       -- the hypervisor domain name, when it runs on a VM rather than on
                 the host directly. This is the name `virsh` answers to, which is
                 NOT the network name and NOT necessarily the guest's own
                 hostname. All four can differ on one machine; writing the
                 inequality down is the point.
  hypervisor  -- which machine runs that domain. Separate from `guest` so a
                 check can read both without parsing.
  project_id  -- the STATE.md front-matter `id` this machine serves, when it
                 serves exactly one. Blank when it serves several.
  path        -- where the code/data actually is
  entrypoint  -- the file you actually run / the table you actually read
  state_doc   -- where its live status lives (if any)
  status      -- live / paused / planned

------------------------------------------------------------------------------
## KSS
  what        : this repository -- the doctrine layer for everything listed here
  host        : this machine
  netname     :
  guest       :
  hypervisor  :
  project_id  : kss
  path        : <where you cloned it>
  entrypoint  : kss/PRIMER.md
  state_doc   : STATE.md
  status      : live

# One row, and it is the only one that is true on every installation. Add yours
# below as they come into being -- a project may not reach `status: building`
# without one (SPEC 9).
