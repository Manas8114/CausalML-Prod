graph [
  directed 1
  node [ id "T" label "T" ]
  node [ id "Y" label "Y" ]
  node [ id "M" label "M" ]
  node [ id "Z" label "Z" ]
  edge [ source "Z" target "T" ]
  edge [ source "Z" target "Y" ]
  edge [ source "T" target "M" ]
  edge [ source "M" target "Y" ]
  edge [ source "T" target "Y" ]
]
