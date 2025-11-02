 nano ~/.ssh/config
10319  eval "$(ssh-agent -s)"\nssh-add ~/.ssh/id_ed25519_personal
10320  ssh -T git@github.com\n
10321  git push origin master\n
10322  nano ~/.ssh/config\n
10323  eval "$(ssh-agent -s)"\nssh-add ~/.ssh/id_ed25519
10324  ssh -T github-turtlemint\n




# Company GitHub (Turtlemint)
Host github-personal
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519_personal
  IdentitiesOnly yes




  id_ed25519_personal




  # Company GitHub (Turtlemint)
Host github-turtlemint
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519
  IdentitiesOnly yes

