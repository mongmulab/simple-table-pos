import React, { createContext, useCallback, useContext, useState } from "react";
import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Snackbar,
  Alert,
} from "@mui/material";

const UIContext = createContext(null);

export function useUI() {
  return useContext(UIContext);
}

export function UIProvider({ children }) {
  const [toastMsg, setToastMsg] = useState(null);
  const [toastSeverity, setToastSeverity] = useState("info");
  const [confirmState, setConfirmState] = useState(null);

  const toast = useCallback((msg, severity = "info") => {
    setToastMsg(msg);
    setToastSeverity(severity);
  }, []);

  // confirm(message, {danger, okText, title}) -> Promise<boolean>
  const confirm = useCallback((message, opts = {}) => {
    return new Promise((resolve) => {
      setConfirmState({ message, opts, resolve });
    });
  }, []);

  const closeConfirm = (result) => {
    if (confirmState) confirmState.resolve(result);
    setConfirmState(null);
  };

  return (
    <UIContext.Provider value={{ toast, confirm }}>
      {children}

      <Snackbar
        open={!!toastMsg}
        autoHideDuration={2400}
        onClose={() => setToastMsg(null)}
        anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
      >
        <Alert
          onClose={() => setToastMsg(null)}
          severity={toastSeverity}
          variant="filled"
          sx={{ fontSize: "1.1rem", py: 1.5, px: 3, alignItems: "center" }}
        >
          {toastMsg}
        </Alert>
      </Snackbar>

      <Dialog open={!!confirmState} onClose={() => closeConfirm(false)} maxWidth="xs" fullWidth>
        <DialogTitle sx={{ fontSize: "1.4rem", fontWeight: 800 }}>
          {confirmState?.opts.title || "확인"}
        </DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ fontSize: "1.15rem", whiteSpace: "pre-wrap", color: "text.primary" }}>
            {confirmState?.message}
          </DialogContentText>
        </DialogContent>
        <DialogActions sx={{ p: 2, gap: 1 }}>
          <Button variant="outlined" color="inherit" onClick={() => closeConfirm(false)}>
            취소
          </Button>
          <Button
            variant="contained"
            color={confirmState?.opts.danger ? "error" : "primary"}
            onClick={() => closeConfirm(true)}
          >
            {confirmState?.opts.okText || "확인"}
          </Button>
        </DialogActions>
      </Dialog>
    </UIContext.Provider>
  );
}
