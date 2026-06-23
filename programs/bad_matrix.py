n = 100
a = [[1.0]*n for _ in range(n)]
b = [[1.0]*n for _ in range(n)]
c = [[sum(a[i][k]*b[k][j] for k in range(n))
      for j in range(n)] for i in range(n)]