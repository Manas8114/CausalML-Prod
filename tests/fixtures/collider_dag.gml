graph [
  directed 1
  node [ id "T" label "T" ]
  node [ id "Y" label "Y" ]
  node [ id "C" label "C" ]
  node [ id "Z" label "Z" ]
  edge [ source "Z" target "T" ]
  edge [ source "Z" target "Y" ]
  edge [ source "T" target "Y" ]
  edge [ source "T" target "C" ]
  edge [ source "Y" target "C" ]
]
